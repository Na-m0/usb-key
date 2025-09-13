#! /usr/bin/python
# -*- coding:utf-8 -*-
from flask import Blueprint
from flask import Flask, request, render_template, redirect, url_for, abort, flash, session, g

from connexion_db import get_db

client_liste_envies = Blueprint('client_liste_envies', __name__,
                        template_folder='templates')


@client_liste_envies.route('/client/envie/add', methods=['get'])
def client_liste_envies_add():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    id_article = request.args.get('id_article')

    # Check if the article is already in the client's wishlist
    sql = "SELECT * FROM liste_envie WHERE id_utilisateur=%s AND id_cle_usb=%s"
    val = (id_client, id_article)
    mycursor.execute(sql, val)
    result = mycursor.fetchone()

    if result is not None:
        # The article is already in the wishlist
        flash('Cet article est déjà dans votre liste d\'envie', 'warning')
    else:
        # Update the value of 'liste_envie' column of 'cle_usb' table to 1 for the given article ID
        sql = "UPDATE cle_usb SET liste_envie = %s WHERE id_cle_usb = %s"
        val = (1, id_article)
        mycursor.execute(sql, val)
        get_db().commit()

        # Insert the article into the client's wishlist
        sql = "INSERT INTO liste_envie VALUES (%s, %s, current_date)"
        mycursor.execute(sql, (id_client, id_article,))
        get_db().commit()

        flash('Article ajouté à votre liste d\'envie', 'success')

    return redirect('/client/article/show')


@client_liste_envies.route('/client/envie/delete', methods=['get'])
def client_liste_envies_delete():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    id_article = request.args.get('id_article')

    # Update the value of 'liste_envie' column of 'cle_usb' table to 0 for the given article ID
    sql = "UPDATE cle_usb SET liste_envie = %s WHERE id_cle_usb = %s"
    val = (0, id_article)
    mycursor.execute(sql, val)
    get_db().commit()

    # Delete the corresponding record from the 'liste_envie' table
    sql = "DELETE FROM liste_envie WHERE id_utilisateur = %s AND id_cle_usb = %s"
    val = (id_client, id_article)
    mycursor.execute(sql, val)
    get_db().commit()

    return redirect('/client/envies/show')

@client_liste_envies.route('/client/envies/show', methods=['get'])
def client_liste_envies_show():
    mycursor = get_db().cursor()
    id_client = session['id_user']

    # Récupération des données de la table liste_envie
    query = "SELECT cle_usb.nom_cle, cle_usb.id_cle_usb, cle_usb.prix_cle, cle_usb.stock, cle_usb.photo_cle, liste_envie.date_update " \
            "FROM liste_envie " \
            "JOIN cle_usb ON cle_usb.id_cle_usb = liste_envie.id_cle_usb " \
            "WHERE liste_envie.id_utilisateur = %s " \
            "ORDER BY liste_envie.date_update DESC"
    mycursor.execute(query, (id_client,))
    articles_liste_envies = mycursor.fetchall()

    # Récupération des données de la table historique
    query = "SELECT cle_usb.nom_cle, cle_usb.id_cle_usb, cle_usb.prix_cle, cle_usb.stock, cle_usb.photo_cle, historique.date_consultation " \
            "FROM historique " \
            "JOIN cle_usb ON cle_usb.id_cle_usb = historique.id_cle_usb " \
            "WHERE historique.id_utilisateur = %s " \
            "ORDER BY historique.date_consultation DESC"
    mycursor.execute(query, (id_client,))
    articles_historique = mycursor.fetchall()

    return render_template('client/liste_envies/liste_envies_show.html'
                           ,articles_liste_envies=articles_liste_envies
                           , articles_historique=articles_historique
                           #, nb_liste_envies= nb_liste_envies
                           )


def client_historique_add(article_id, client_id):
    mycursor = get_db().cursor()
    client_id = session['id_user']
    # rechercher si l'article pour cet utilisateur est dans l'historique
    sql = '''SELECT * FROM historique WHERE id_utilisateur = %s AND id_cle_usb = %s'''
    mycursor.execute(sql, (client_id, article_id))
    historique_produit = mycursor.fetchone()

    # sinon, ajouter une nouvelle entrée dans l'historique
    sql = '''INSERT INTO historique (id_utilisateur, id_cle_usb, date_consultation) VALUES (%s, %s, current_date)'''
    mycursor.execute(sql, (client_id, article_id, ))
    get_db().commit()

    # récupérer tous les historiques de l'utilisateur pour l'affichage
    sql = '''SELECT * FROM historique WHERE id_utilisateur = %s ORDER BY date_consultation DESC LIMIT 6'''
    mycursor.execute(sql, (client_id,))
    historiques = mycursor.fetchall()

    return historiques



@client_liste_envies.route('/client/envies/up', methods=['get'])
@client_liste_envies.route('/client/envies/down', methods=['get'])
@client_liste_envies.route('/client/envies/last', methods=['get'])
@client_liste_envies.route('/client/envies/first', methods=['get'])
def client_liste_envies_article_move():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    id_article = request.args.get('id_article')
  
    return redirect('/client/envies/show')
