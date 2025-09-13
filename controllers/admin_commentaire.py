#! /usr/bin/python
# -*- coding:utf-8 -*-
from flask import Blueprint
from flask import Flask, request, render_template, redirect, abort, flash, session

from connexion_db import get_db

admin_commentaire = Blueprint('admin_commentaire', __name__,
                        template_folder='templates')


@admin_commentaire.route('/admin/article/commentaires', methods=['GET'])
def admin_article_details():
    mycursor = get_db().cursor()
    id_article =  request.args.get('id_article', None)

    # Récupérer tous les commentaires sur la clé USB triés par date croissante
    sql = '''SELECT * FROM commentaire
                 INNER JOIN cle_usb ON cle_usb.id_cle_usb = commentaire.id_cle_usb
                 INNER JOIN utilisateur ON utilisateur.id_utilisateur = commentaire.id_utilisateur
                 WHERE commentaire.id_cle_usb = {}
                 ORDER BY commentaire.date_publication ASC'''.format(id_article)
    mycursor.execute(sql)
    commentaires = mycursor.fetchall()

    #Récupérer les caractéristiques de la clé usb
    sql = "SELECT * FROM cle_usb WHERE id_cle_usb = {}".format(id_article)
    mycursor.execute(sql)
    article = mycursor.fetchone()
    return render_template('admin/article/show_article_commentaires.html'
                           , commentaires=commentaires
                           , article=article
                           )

@admin_commentaire.route('/admin/article/commentaires/delete', methods=['POST'])
def admin_comment_delete():
    mycursor = get_db().cursor()
    id_utilisateur = request.form.get('id_utilisateur', None)
    id_article = request.form.get('id_article', None)
    date_publication = request.form.get('date_publication', None)
    sql = '''DELETE FROM commentaire WHERE id_utilisateur = %s AND id_cle_usb = %s AND date_publication = %s'''
    tuple_delete = (id_utilisateur, id_article, date_publication)
    mycursor.execute(sql, tuple_delete)
    get_db().commit()
    return redirect('/admin/article/commentaires?id_article=' + id_article)


@admin_commentaire.route('/admin/article/commentaires/repondre', methods=['POST','GET'])
def admin_comment_add():
    if request.method == 'GET':
        id_utilisateur = request.args.get('id_utilisateur', None)
        id_article = request.args.get('id_article', None)
        date_publication = request.args.get('date_publication', None)
        return render_template('admin/article/add_commentaire.html',id_utilisateur=id_utilisateur,id_article=id_article,date_publication=date_publication )

    mycursor = get_db().cursor()
    id_utilisateur = session['id_user']   #1 admin
    id_article = request.form.get('id_article', None)
    date_publication = request.form.get('date_publication', None)
    commentaire = request.form.get('commentaire', None)
    sql = '''    
            INSERT INTO commentaire(id_cle_usb, id_utilisateur, date_publication, commentaire, valider)
            VALUES (%s, %s, NOW(), %s, 1)
   '''
    tuple_answer = (id_article, id_utilisateur, commentaire)
    mycursor.execute(sql, tuple_answer)
    get_db().commit()
    return redirect('/admin/article/commentaires?id_article='+id_article)


@admin_commentaire.route('/admin/article/commentaires/valider', methods=['POST','GET'])
def admin_comment_valider():
    id_article = request.args.get('id_article', None)
    mycursor = get_db().cursor()
    sql = '''   UPDATE commentaire 
    SET valider = 1 
    WHERE id_cle_usb = %s  '''
    mycursor.execute(sql, (id_article,))
    get_db().commit()
    return redirect('/admin/article/commentaires?id_article='+id_article)