#! /usr/bin/python
# -*- coding:utf-8 -*-
from flask import Blueprint
from flask import Flask, request, render_template, redirect, abort, flash, session

from connexion_db import get_db

admin_dataviz = Blueprint('admin_dataviz', __name__,
                          template_folder='templates')


@admin_dataviz.route('/admin/dataviz/etat1')
def show_dataviz():
    mycursor = get_db().cursor()
    sql_adresses_commandes_par_utilisateur = '''
        SELECT u.nom, COUNT(DISTINCT a.id_adresse) as nb_adresses_livraison, COUNT(DISTINCT c.id_commande) as nb_commandes
        FROM utilisateur u
        LEFT JOIN commande c ON u.id_utilisateur = c.id_utilisateur
        LEFT JOIN adresse a ON u.id_utilisateur = a.id_utilisateur AND a.id_adresse = c.id_adresse_livraison
        GROUP BY u.id_utilisateur
        ORDER BY u.nom;
    '''
    mycursor.execute(sql_adresses_commandes_par_utilisateur)
    datas_show = mycursor.fetchall()
    print(datas_show)
    labels = [str(row['nom']) for row in datas_show]
    values_adresses = [int(row['nb_adresses_livraison']) for row in datas_show]
    values_commandes = [int(row['nb_commandes']) for row in datas_show]

    return render_template('admin/dataviz/dataviz_etat_1.html'
                           , datas_show=datas_show
                           , labels=labels
                           , values_adresses=values_adresses
                           , values_commandes=values_commandes)




