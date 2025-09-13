#! /usr/bin/python
# -*- coding:utf-8 -*-
from flask import Blueprint
from flask import Flask, request, render_template, redirect, url_for, abort, flash, session, g

from connexion_db import get_db

client_coordonnee = Blueprint('client_coordonnee', __name__,
                        template_folder='templates')

@client_coordonnee.route('/client/coordonnee/show')
def client_coordonnee_show():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    sql_adresse = """
        SELECT *
        FROM adresse
        WHERE id_utilisateur = %s and est_valide=1;
    """
    mycursor.execute(sql_adresse,(id_client,))
    adresses = mycursor.fetchall()

    sql_utilisateur = """
            SELECT *
            FROM utilisateur
            WHERE id_utilisateur = %s;
        """
    mycursor.execute(sql_utilisateur, (id_client,))
    utilisateur = mycursor.fetchone()

    sql_total_adresse = '''
        SELECT COUNT(id_adresse) AS nb_adresses
        FROM adresse
        WHERE id_utilisateur = %s  and est_valide = 1;
        '''
    mycursor.execute(sql_total_adresse, (id_client,))
    nb_adresses = mycursor.fetchone()
    return render_template('client/coordonnee/show_coordonnee.html'
                           , utilisateur=utilisateur
                           , adresses=adresses
                           , nb_adresses=nb_adresses
                           )


@client_coordonnee.route('/client/coordonnee/edit', methods=['GET'])
def client_coordonnee_edit():
    mycursor = get_db().cursor()
    # Récupérer les informations de l'utilisateur
    id_client = session['id_user']
    sql="""
    SELECT *
    FROM utilisateur
    WHERE id_utilisateur = %s;
    """
    mycursor.execute(sql, (id_client,))
    utilisateur = mycursor.fetchone()


    return render_template('client/coordonnee/edit_coordonnee.html'
                           ,utilisateur=utilisateur
                           )

@client_coordonnee.route('/client/coordonnee/edit', methods=['POST'])
def client_coordonnee_edit_valide():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    nom = request.form.get('nom')
    login = request.form.get('login')
    email = request.form.get('email')

    # Check for duplicate email or login
    check_sql = "SELECT * FROM utilisateur WHERE email = %s OR login = %s"
    mycursor.execute(check_sql, (email, login))
    rows = mycursor.fetchall()
    if len(rows) > 0:
        flash(u"Cet email ou ce login existe déjà pour un autre utilisateur", 'alert-warning')
        return render_template('client/coordonnee/edit_coordonnee.html', utilisateur=None)

    # Update user info
    update_sql = "UPDATE utilisateur SET login = %s, nom = %s, email = %s WHERE id_utilisateur = %s;"
    mycursor.execute(update_sql, (login, nom, email, id_client))
    get_db().commit()

    # Get updated user info
    select_sql = "SELECT * FROM utilisateur WHERE id_utilisateur = %s"
    mycursor.execute(select_sql, (id_client,))
    utilisateur = mycursor.fetchone()

    return render_template('client/coordonnee/show', utilisateur=utilisateur)




@client_coordonnee.route('/client/coordonnee/delete_adresse', methods=['POST'])
def client_coordonnee_delete_adresse():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    id_adresse = request.form.get('id_adresse')

    # Update the est_valide column of the selected address to 0
    update_sql = "UPDATE adresse SET est_valide=%s WHERE id_adresse=%s AND id_utilisateur=%s"
    mycursor.execute(update_sql, (0, id_adresse, id_client))
    get_db().commit()

    return redirect('/client/coordonnee/show')


@client_coordonnee.route('/client/coordonnee/add_adresse')
def client_coordonnee_add_adresse():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    # Récupérer les informations de l'adresse de l
    sql = """
        SELECT *
        FROM utilisateur
        WHERE id_utilisateur = %s;
        """
    mycursor.execute(sql, (id_client,))
    utilisateur = mycursor.fetchone()

    return render_template('client/coordonnee/add_adresse.html',
                           utilisateur=utilisateur)


@client_coordonnee.route('/client/coordonnee/add_adresse', methods=['POST'])
def client_coordonnee_add_adresse_valide():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    nom = request.form.get('nom_adresse')
    rue = request.form.get('rue')
    code_postal = request.form.get('code_postal')
    ville = request.form.get('ville')

    # Check if the address already exists
    select_sql = "SELECT * FROM adresse WHERE nom_adresse = %s AND id_utilisateur = %s"
    mycursor.execute(select_sql, (nom, id_client))
    result = mycursor.fetchone()
    if result is not None:
        # Address already exists, handle the error appropriately
        flash("L'adresse existe déjà")
        return redirect('/client/coordonnee/show')

    # Check if the address already exists
    select_sql = "SELECT * FROM adresse WHERE rue = %s AND id_utilisateur = %s"
    mycursor.execute(select_sql, (rue, id_client))
    result = mycursor.fetchone()
    if result is not None:
        flash("L'adresse existe déjà")
        return redirect('/client/coordonnee/show')

    # Vérifier le nombre d'adresses existantes
    sql_count = '''
        SELECT COUNT(nom_adresse) FROM adresse
        WHERE id_utilisateur = %s and est_valide=1;
    '''
    mycursor.execute(sql_count, (id_client,))
    count = mycursor.fetchone()['COUNT(nom_adresse)']
    print("Count ", count)
    if count <= 3:
        # Insert new address
        insert_sql = "INSERT INTO adresse (nom_adresse, rue, code_postal, ville, id_utilisateur, est_valide) VALUES (%s, %s, %s, %s, %s, 1)"
        mycursor.execute(insert_sql, (nom, rue, code_postal, ville, id_client))
        get_db().commit()
    else:
        flash(u'Vous avez déjà ajouté 4 adresses.', 'alert-warning')

    return redirect('/client/coordonnee/show')



@client_coordonnee.route('/client/coordonnee/edit_adresse')
def client_coordonnee_edit_adresse():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    id_adresse = request.args.get('id_adresse')


    sql="""
    SELECT id_adresse, nom_adresse, rue, code_postal, ville
    FROM adresse
    WHERE id_utilisateur = %s and id_adresse= %s
    """
    mycursor.execute(sql, (id_client,id_adresse,))
    adresse = mycursor.fetchone()

    sql_user = """
        SELECT *
            FROM utilisateur
            WHERE id_utilisateur = %s;
        """
    mycursor.execute(sql_user, (id_client,))
    utilisateur = mycursor.fetchone()



    return render_template('/client/coordonnee/edit_adresse.html'
                            ,utilisateur=utilisateur
                            ,adresse=adresse
                           )

@client_coordonnee.route('/client/coordonnee/edit_adresse', methods=['POST'])
def client_coordonnee_edit_adresse_recoit():
    mycursor = get_db().cursor()
    id_client = session['id_user']
    nom = request.form.get('nom_adresse')
    rue = request.form.get('rue')
    code_postal = request.form.get('code_postal')
    ville = request.form.get('ville')
    id_adresse = request.form.get('id_adresse')

    # Update the selected address
    update_sql = "UPDATE adresse SET nom_adresse=%s, rue=%s, code_postal=%s, ville=%s WHERE id_adresse=%s AND id_utilisateur=%s"
    mycursor.execute(update_sql, (nom, rue, code_postal, ville, id_adresse, id_client))
    get_db().commit()

    return redirect('/client/coordonnee/show')
