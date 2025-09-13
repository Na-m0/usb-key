#! /usr/bin/python
# -*- coding:utf-8 -*-
from flask import Blueprint
from flask import Flask, request, render_template, redirect, url_for, abort, flash, session, g
from datetime import datetime
from connexion_db import get_db

client_commande = Blueprint('client_commande', __name__,
                        template_folder='templates')


@client_commande.route('/client/commande/valide', methods=['POST'])
def client_commande_valide():
    mycursor = get_db().cursor()
    id_client = session['id_user']


    #selection des articles d'un panier
    sql = ''' 
    SELECT  nom_cle as nom, quantite, prix_cle as prix, cu.stock AS stock, ligne_panier.id_cle_usb AS id_article
    FROM ligne_panier
    JOIN cle_usb cu on cu.id_cle_usb = ligne_panier.id_cle_usb
    WHERE id_utilisateur = %s;
    '''
    #articles_panier = []
    mycursor.execute(sql, id_client)
    articles_panier = mycursor.fetchall()

    #selection du prix total du panier
    if len(articles_panier) >= 1:
        sql = '''
        SELECT SUM(prix_cle*quantite) as prix_total
        FROM ligne_panier
        JOIN cle_usb cu on cu.id_cle_usb = ligne_panier.id_cle_usb
        WHERE id_utilisateur = %s;
        '''
        mycursor.execute(sql, id_client)
        prix_total = mycursor.fetchone()
    else:
        prix_total = None
    # etape 2 : selection des adresses

    sql = ''' SELECT *
                     FROM adresse
                     WHERE id_utilisateur = %s and est_valide = 1'''
    mycursor.execute(sql, (id_client,))
    adresses = mycursor.fetchall()
    print("adresse = ", adresses)

    # vérification de l'adresse de facturation et de livraison
    ad_livraison = request.form.get('adresse_livraison')
    print("livraison : ", ad_livraison)
    ad_facturation = request.form.get('adresse_facturation')
    print("facturation : ", ad_facturation)
    if ad_livraison is not None and ad_facturation is not None:
        meme_adresse = (ad_livraison == ad_facturation)
    else:
        meme_adresse = False


    return render_template('client/boutique/panier_validation_adresses.html'
                           , adresses=adresses
                           , articles_panier=articles_panier
                           , prix_total=prix_total
                           , validation=1
                           , meme_adresse=meme_adresse
                           )

@client_commande.route('/client/commande/add', methods=['POST'])
def client_commande_add():
    mycursor = get_db().cursor()

    date = datetime.now().strftime('%Y-%m-%d')
    id_user = session['id_user']
    id_adresse_facturation = request.form.get('id_adresse_facturation')  # récupérer l'id de l'adresse de facturation depuis le formulaire HTML
    id_adresse_livraison = request.form.get('id_adresse_livraison')  # récupérer l'id de l'adresse de livraison depuis le formulaire HTML
    print("Les adresses sont : ", id_adresse_livraison, id_adresse_facturation)
    tuple = (date, id_user, id_adresse_facturation, id_adresse_livraison)

    sql = "insert into commande(date_commande, id_etat, id_utilisateur, id_adresse_facturation, id_adresse_livraison) values(%s,1,%s,%s,%s);"
    mycursor.execute(sql, tuple)

    sql = "select last_insert_id() as last_insert_id from commande where id_utilisateur = %s;"
    mycursor.execute(sql, id_user)
    commande_last_id = mycursor.fetchone()

    sql = "select * from ligne_panier where id_utilisateur = %s;"
    mycursor.execute(sql, id_user)
    panier = mycursor.fetchall()

    for item in panier:
        sql = "select prix_cle from cle_usb where id_cle_usb = %s;"
        mycursor.execute(sql, item['id_cle_usb'])
        prix = mycursor.fetchone()
        sql = '''insert into ligne_commande(id_cle_usb, id_commande, prix, quantite) values (%s,%s,%s,%s);'''
        mycursor.execute(sql, (item['id_cle_usb'], commande_last_id['last_insert_id'], prix['prix_cle'], item['quantite']))

    sql = '''select * from ligne_commande;'''
    mycursor.execute(sql)
    resultat = mycursor.fetchall()
    print(resultat)

    sql = "delete from ligne_panier where id_utilisateur = %s;"
    mycursor.execute(sql, id_user)
    get_db().commit()
    flash(u'Commande ajoutée')
    return redirect('/client/article/show')




@client_commande.route('/client/commande/show', methods=['get','post'])
def client_commande_show():
    mycursor = get_db().cursor()
    id_client = session['id_user']

    sql = '''  SELECT date_commande AS date_achat, SUM(lc.quantite) AS nbr_articles, SUM(lc.prix*lc.quantite) AS prix_total, e.libelle_etat AS libelle, commande.id_etat AS etat_id, lc.id_commande AS id_commande
               FROM commande
               JOIN ligne_commande lc on commande.id_commande = lc.id_commande
               JOIN etat e on commande.id_etat = e.id_etat
               WHERE id_utilisateur = %s
               GROUP BY id_commande
               ORDER BY commande.id_etat, commande.date_commande; '''

    mycursor.execute(sql, id_client)
    commandes = mycursor.fetchall()


    articles_commande = None
    commande_adresses = None
    id_commande = request.args.get('id_commande', None)
    if id_commande != None:
        print(id_commande)
        sql = ''' SELECT nom_cle AS nom, prix, quantite, prix*quantite AS prix_ligne
                  FROM commande
                  JOIN ligne_commande lc on commande.id_commande = lc.id_commande
                  JOIN cle_usb on lc.id_cle_usb = cle_usb.id_cle_usb
                  WHERE commande.id_commande=%s; '''
        mycursor.execute(sql, (id_commande))
        articles_commande = mycursor.fetchall()


        # partie 2 : selection de l'adresse de livraison et de facturation de la commande selectionnée
        sql = '''SELECT af.nom_adresse AS nom_facturation, al.nom_adresse AS nom_livraison, af.rue AS rue_facturation, al.rue AS rue_livraison, af.code_postal AS code_postal_facturation, al.code_postal AS code_postal_livraison, af.ville AS ville_facturation, al.ville AS ville_livraison
                         FROM commande
                         LEFT JOIN adresse af ON commande.id_adresse_facturation = af.id_adresse
                         LEFT JOIN adresse al ON commande.id_adresse_livraison = al.id_adresse
                         WHERE commande.id_commande=%s;'''
        mycursor.execute(sql, (id_commande,))
        commande_adresses = mycursor.fetchone()


    return render_template('client/commandes/show.html'
                           , commandes=commandes
                           , articles_commande=articles_commande
                           , commande_adresses=commande_adresses
                           )

