#! /usr/bin/python
# -*- coding:utf-8 -*-
from flask import Blueprint
from flask import Flask, request, render_template, redirect, url_for, abort, flash, session, g

from connexion_db import get_db

from controllers.client_liste_envies import client_historique_add

client_commentaire = Blueprint('client_commentaire', __name__,
                        template_folder='templates')



@client_commentaire.route('/client/article/details', methods=['GET'])
def client_article_details():
    mycursor = get_db().cursor()

    id_article = request.args.get('id_article', None)
    print(id_article)  # ça fonctionne, je récupère le bon
    id_client = session['id_user']
    print(id_client)  #

    client_historique_add(id_article, session['id_user'])

    sql = '''SELECT nom_cle, photo_cle, prix_cle, description_cle, id_cle_usb 
          FROM cle_usb 
          WHERE id_cle_usb = %s;
          '''
    print(sql)
    mycursor.execute(sql, (id_article,))
    cle_usb = mycursor.fetchone()
    print(cle_usb)

    sql = '''
    SELECT commentaire.commentaire, commentaire.date_publication, utilisateur.nom, utilisateur.id_utilisateur
    FROM commentaire
    INNER JOIN cle_usb ON cle_usb.id_cle_usb = commentaire.id_cle_usb
    INNER JOIN utilisateur ON utilisateur.id_utilisateur = commentaire.id_utilisateur
    WHERE cle_usb.id_cle_usb = %s and commentaire.valider = 1;
    '''
    mycursor.execute(sql, (id_article, ))
    commentaires = mycursor.fetchall()
    print(commentaires)

    # essayer avec ligne commande
    sql = '''
        SELECT COUNT(*) AS nb_commandes_article
        FROM cle_usb
        JOIN ligne_commande ON cle_usb.id_cle_usb = ligne_commande.id_cle_usb
        JOIN commande ON ligne_commande.id_commande = commande.id_commande
        JOIN utilisateur ON commande.id_utilisateur = utilisateur.id_utilisateur
        WHERE utilisateur.id_utilisateur = %s AND cle_usb.id_cle_usb = %s;

    '''
    mycursor.execute(sql, (id_client, id_article,))
    commandes_articles = mycursor.fetchone()

    sql = '''
    SELECT (SUM(note.note)/COUNT(note.note)) AS moy_notes, COUNT(note.note) AS nb_notes
    FROM note 
    INNER JOIN cle_usb ON cle_usb.id_cle_usb = note.id_cle_usb
    WHERE cle_usb.id_cle_usb = %s;
    '''
    mycursor.execute(sql, (id_article,))
    note = mycursor.fetchone()
    print('note', note)

    # La note de l'utilisateur
    sql = '''
        SELECT note
        FROM note
        WHERE id_utilisateur = %s and id_cle_usb = %s;
        '''
    mycursor.execute(sql, (id_client, id_article,))
    note_utilisateur = mycursor.fetchone()

    sql_total_comment = '''
    SELECT COUNT(commentaire) AS nb_commentaires_total
    FROM commentaire
    WHERE id_cle_usb = %s;
    '''
    mycursor.execute(sql_total_comment, (id_article,))
    nb_commentaires = mycursor.fetchone()
    sql_comment_user = '''
        SELECT COUNT(commentaire) AS nb_commentaires_utilisateur
        FROM commentaire
        WHERE id_cle_usb = %s and id_utilisateur =%s;
        '''
    mycursor.execute(sql_comment_user, (id_article, id_client,))
    nb_commentaires_utilisateur = mycursor.fetchone()


    return render_template('client/article_info/article_details.html'
                           , cle_usb=cle_usb
                           , commentaires=commentaires
                           , commandes_articles=commandes_articles
                           , note=note
                           , nb_commentaires=nb_commentaires
                           , nb_commentaires_utilisateur = nb_commentaires_utilisateur
                           , note_utilisateur = note_utilisateur
                           # ajouter cle_usb au pluriel pour le for dans la vue
                           )


@client_commentaire.route('/client/commentaire/add', methods=['POST'])
def client_comment_add():
    mycursor = get_db().cursor()
    commentaire = request.form.get('commentaire', None)
    id_client = session['id_user']
    id_article = request.form.get('id_article', None)
    #print(id_article)
    if commentaire == '':
        flash(u'Commentaire non prise en compte')
        return redirect('/client/article/details?id_article='+id_article)
    if commentaire != None and len(commentaire)>0 and len(commentaire) <3 :
        flash(u'Commentaires en plus de 2 caractères','alert-warning')
        return redirect('/client/article/details?id_article='+id_article)

    # Vérifier le nombre de commentaires existants
    sql_count = '''
        SELECT COUNT(commentaire) FROM commentaire
        WHERE id_utilisateur = %s AND id_cle_usb = %s
    '''
    mycursor.execute(sql_count, (id_client, id_article))
    count = mycursor.fetchone()['COUNT(commentaire)']
    print("Count ", count)

    if count <= 2:
        tuple_insert = (id_client, id_article, commentaire)
        print(tuple_insert)
        sql = '''
                INSERT INTO commentaire (id_utilisateur, id_cle_usb, date_publication, commentaire, valider) 
                VALUES (%s, %s, NOW(), %s, 0)
            '''
        mycursor.execute(sql, tuple_insert)
        get_db().commit()
    else:
        flash(u'Vous avez déjà ajouté 3 commentaires pour cet article.', 'alert-warning')

    return redirect('/client/article/details?id_article='+str(id_article))


@client_commentaire.route('/client/commentaire/delete', methods=['POST'])
def client_comment_delete():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    id_article = request.form.get('id_article', None)
    date_publication = request.form.get('date_publication', None)
    sql = '''DELETE FROM commentaire WHERE id_utilisateur = %s AND id_cle_usb = %s AND date_publication = %s'''
    tuple_delete=(id_client,id_article, date_publication)
    mycursor.execute(sql, tuple_delete)
    get_db().commit()
    return redirect('/client/article/details?id_article='+str(id_article))

@client_commentaire.route('/client/note/add', methods=['POST'])
def client_note_add():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    note = request.form.get('note', None)
    id_article = request.form.get('id_article', None)
    tuple_insert = (note, id_client, id_article)
    print(tuple_insert)
    sql = '''
        INSERT INTO note(note, id_utilisateur, id_cle_usb)
        VALUES (%s, %s, %s); '''
    mycursor.execute(sql, tuple_insert)
    get_db().commit()
    return redirect('/client/article/details?id_article='+id_article)

@client_commentaire.route('/client/note/edit', methods=['POST'])
def client_note_edit():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    note = request.form.get('note', None)
    id_article = request.form.get('id_article', None)
    tuple_update = (note, id_client, id_article)
    print(tuple_update)
    sql = '''
    UPDATE note 
    SET note = %s
    WHERE id_utilisateur = %s AND id_cle_usb = %s;
  '''
    mycursor.execute(sql, tuple_update)
    get_db().commit()
    return redirect('/client/article/details?id_article='+id_article)

@client_commentaire.route('/client/note/delete', methods=['POST'])
def client_note_delete():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    id_article = request.form.get('id_article', None)
    tuple_delete = (id_client, id_article)
    print(tuple_delete)
    sql = '''
    DELETE FROM note
    WHERE id_utilisateur = %s and id_cle_usb = %s;
    '''
    mycursor.execute(sql, tuple_delete)
    get_db().commit()
    return redirect('/client/article/details?id_article='+id_article)