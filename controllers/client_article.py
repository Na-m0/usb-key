#! /usr/bin/python
# -*- coding:utf-8 -*-
from flask import Blueprint
from flask import Flask, request, render_template, redirect, abort, flash, session

from connexion_db import get_db

client_article = Blueprint('client_article', __name__,
                        template_folder='templates')

@client_article.route('/client/index')
@client_article.route('/client/article/show')              # remplace /client
def client_article_show():                                 # remplace client_index
    mycursor = get_db().cursor()
    id_client = session['id_user']

    sql = " SELECT id_cle_usb AS id_article, nom_cle AS nom, stock AS stock, prix_cle AS prix, photo_cle AS image, liste_envie FROM cle_usb "
    list_param = []
    condition_and = ""
    if "filter_word" in session or "filter_prix_min" in session or "filter_prix_max" in session or "filter_types" in session:
        sql = sql + " where "
    if "filter_word" in session:
        sql = sql + "nom_cle like %s "
        recherche = "%" + session["filter_word"] + "%"
        list_param.append(recherche)
        condition_and = "and "
    if "filter_prix_min" in session or "filter_prix_max" in session:
        sql = sql + condition_and + "prix_cle between %s and %s "
        list_param.append(session["filter_prix_min"])
        list_param.append(session["filter_prix_max"])
        condition_and = "and "
    if "filter_types" in session:
        sql = sql + condition_and + "("
        last_item = session['filter_types'][-1]
        for item in session['filter_types']:
            sql = sql + "id_type_port = %s "
            if item != last_item:
                sql = sql + "or "
            list_param.append(item)
        sql = sql + ")"
    sql = sql + ""
    print(sql)
    tuple_sql = tuple(list_param)
    mycursor.execute(sql, tuple_sql)
    articles = mycursor.fetchall()
    sql = """SELECT id_type_port AS id_type_article
            ,libelle_type_port AS libelle
            FROM type_port;"""
    mycursor.execute(sql)
    type_article = mycursor.fetchall()

    types_article = []

    sql = ''' 
    SELECT nom_cle as nom, quantite, cu.prix_cle as prix, cu.stock AS stock, lp.id_cle_usb AS id_article
    FROM ligne_panier lp
    JOIN cle_usb cu on cu.id_cle_usb = lp.id_cle_usb
    WHERE id_utilisateur = %s;
    '''
    # articles_panier = []
    mycursor.execute(sql, id_client)
    articles_panier = mycursor.fetchall()
    if len(articles_panier) >= 1:
        sql = ''' SELECT SUM(cu.prix_cle*quantite) AS prix_total
                  FROM ligne_panier lp
                  LEFT JOIN cle_usb cu ON lp.id_cle_usb = cu.id_cle_usb
                 WHERE id_utilisateur = %s;'''
        mycursor.execute(sql, id_client)
        prix_total = mycursor.fetchone()
    else:
        prix_total = None

    sql = ''' 
        SELECT nom_cle as nom, cu.prix_cle as prix, cu.stock AS stock, le.id_cle_usb AS id_article
        FROM liste_envie le
        JOIN cle_usb cu on cu.id_cle_usb = le.id_cle_usb
        WHERE id_utilisateur = %s;
        '''
    mycursor.execute(sql, id_client)
    articles_envie = mycursor.fetchall()

    return render_template('client/boutique/panier_article.html'
                           , articles=articles
                           , type_article=type_article
                           , articles_panier=articles_panier
                            , prix_total=prix_total
                           , items_filtre=types_article
                           , articles_envie=articles_envie
                           )
