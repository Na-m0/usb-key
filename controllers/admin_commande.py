#! /usr/bin/python
# -*- coding:utf-8 -*-
from flask import Blueprint
from flask import Flask, request, render_template, redirect, flash, session

from connexion_db import get_db

admin_commande = Blueprint('admin_commande', __name__,
                        template_folder='templates')

@admin_commande.route('/admin')
@admin_commande.route('/admin/commande/index')
def admin_index():
    return render_template('admin/layout_admin.html')


@admin_commande.route('/admin/commande/show', methods=['get','post'])
def admin_commande_show():
    mycursor = get_db().cursor()
    admin_id = session['id_user']
    sql = '''  SELECT date_commande AS date_achat, SUM(lc.quantite) AS nbr_articles, SUM(lc.prix*lc.quantite) AS prix_total, e.libelle_etat AS libelle, commande.id_etat AS etat_id,lc.id_commande AS id_commande, u.nom AS nom_client
               FROM commande
               JOIN ligne_commande lc on commande.id_commande = lc.id_commande
               JOIN etat e on commande.id_etat = e.id_etat
               JOIN utilisateur u on commande.id_utilisateur = u.id_utilisateur
               GROUP BY id_commande
               ORDER BY commande.id_etat, date_commande DESC ,SUM(lc.prix*lc.quantite) DESC
               '''

    mycursor.execute(sql)
    commandes = mycursor.fetchall()

    articles_commande = None
    commande_adresses = None
    id_commande = request.args.get('id_commande', None)
    print(id_commande)
    if id_commande != None:
        sql = '''  SELECT nom_cle AS nom, prix, quantite, prix*quantite AS prix_ligne
                  FROM commande
                  JOIN ligne_commande lc on commande.id_commande = lc.id_commande
                  JOIN cle_usb on lc.id_cle_usb = cle_usb.id_cle_usb
                  WHERE commande.id_commande=%s;  '''
        mycursor.execute(sql, (id_commande))
        articles_commande = mycursor.fetchall()

        # Selection de l'adresse de livraison et de facturation de la commande sélectionnée
        sql = ''' SELECT af.nom_adresse AS nom_facturation, al.nom_adresse AS nom_livraison, af.rue AS rue_facturation, al.rue AS rue_livraison, af.code_postal AS code_postal_facturation, al.code_postal AS code_postal_livraison, af.ville AS ville_facturation, al.ville AS ville_livraison
        FROM commande c
                         JOIN adresse af ON c.id_adresse_facturation = af.id_adresse
                         JOIN adresse al ON c.id_adresse_livraison = al.id_adresse
                         WHERE c.id_commande = %s
                         '''
        mycursor.execute(sql, (id_commande))
        commande_adresses = mycursor.fetchone()

    return render_template('admin/commandes/show.html'
                           , commandes=commandes
                           , articles_commande=articles_commande
                           , commande_adresses=commande_adresses
                           )


@admin_commande.route('/admin/commande/valider', methods=['get','post'])
def admin_commande_valider():
    mycursor = get_db().cursor()
    commande_id = request.form.get('id_commande', None)
    if commande_id != None:
        print(commande_id)
        sql = '''UPDATE commande SET id_etat = 2 WHERE id_commande = %s     '''
        mycursor.execute(sql, commande_id)
        get_db().commit()
    return redirect('/admin/commande/show')