DROP TABLE IF EXISTS ligne_panier;
DROP TABLE IF EXISTS ligne_commande;
DROP TABLE IF EXISTS commande;
DROP TABLE IF EXISTS etat;
DROP TABLE IF EXISTS commentaire;
DROP TABLE IF EXISTS note;
DROP TABLE IF EXISTS historique;
DROP TABLE IF EXISTS liste_envie;
DROP TABLE IF EXISTS declinaison;
DROP TABLE IF EXISTS cle_usb;
DROP TABLE IF EXISTS type_port;
DROP TABLE IF EXISTS couleur;
DROP TABLE IF EXISTS adresse;
DROP TABLE IF EXISTS utilisateur;

CREATE TABLE couleur(
    id_couleur INT AUTO_INCREMENT,
    libelle_couleur VARCHAR(50),
    PRIMARY KEY(id_couleur)
);

CREATE TABLE etat(
    id_etat INT AUTO_INCREMENT,
    libelle_etat VARCHAR(255),
    PRIMARY KEY(id_etat)
);

CREATE TABLE utilisateur(
    id_utilisateur INT AUTO_INCREMENT,
    login VARCHAR(255) UNIQUE,
    email VARCHAR(255) UNIQUE,
    nom VARCHAR(255),
    role VARCHAR(255),
    password VARCHAR(255),
    est_actif BOOLEAN,
    PRIMARY KEY(id_utilisateur)
) ENGINE=InnoDB DEFAULT CHARSET utf8mb4;

CREATE TABLE type_port(
   id_type_port INT AUTO_INCREMENT,
   libelle_type_port VARCHAR(50),
   PRIMARY KEY(id_type_port)
);

CREATE TABLE cle_usb(
   id_cle_usb INT AUTO_INCREMENT,
   nom_cle VARCHAR(50),
   prix_cle DECIMAL(5,2),
   stock INT,
   id_type_port INT NOT NULL,
   id_couleur INT NOT NULL,
   photo_cle VARCHAR(50),
   description_cle VARCHAR(250),
   marque VARCHAR(50),
   fournisseur VARCHAR(50),
   liste_envie tinyint(1),
   PRIMARY KEY(id_cle_usb),
   FOREIGN KEY (id_type_port) REFERENCES type_port(id_type_port),
   FOREIGN KEY (id_couleur) REFERENCES couleur(id_couleur)
);





CREATE TABLE commentaire(
   id_utilisateur INT,
   id_cle_usb INT,
   date_publication DATETIME,
   commentaire VARCHAR(99),
   valider tinyint(1),
   PRIMARY KEY(id_utilisateur, id_cle_usb, date_publication),
   FOREIGN KEY(id_utilisateur) REFERENCES utilisateur(id_utilisateur),
   FOREIGN KEY(id_cle_usb) REFERENCES cle_usb(id_cle_usb)
);

CREATE TABLE note(
   id_utilisateur INT,
   id_cle_usb INT,
   note INT,
   PRIMARY KEY(id_utilisateur, id_cle_usb),
   FOREIGN KEY(id_utilisateur) REFERENCES utilisateur(id_utilisateur),
   FOREIGN KEY(id_cle_usb) REFERENCES cle_usb(id_cle_usb)
);

INSERT INTO couleur(libelle_couleur) VALUES ('Rouge'),('Jaune'),('Bleu'),('Vert'),('Indigo');

INSERT INTO etat(libelle_etat) VALUES ('en attente'),('expédié'),('validé'),('confirmé');

INSERT INTO utilisateur(id_utilisateur,login,email,password,role,nom,est_actif) VALUES
(NULL,'admin','admin@admin.fr',
    'sha256$dPL3oH9ug1wjJqva$2b341da75a4257607c841eb0dbbacb76e780f4015f0499bb1a164de2a893fdbf',
    'ROLE_admin','admin','1'),
(NULL,'client','client@client.fr',
    'sha256$1GAmexw1DkXqlTKK$31d359e9adeea1154f24491edaa55000ee248f290b49b7420ced542c1bf4cf7d',
    'ROLE_client','client','1'),
(NULL,'client2','client2@client2.fr',
    'sha256$MjhdGuDELhI82lKY$2161be4a68a9f236a27781a7f981a531d11fdc50e4112d912a7754de2dfa0422',
    'ROLE_client','client2','1'),
(NULL, 'client3','client3@client3.fr', 'sha256$gmxDDHibnWyt2V8p$44d118603f92929a012ba9b353da36bbd047f14ed6d09f03ed5c148ba5bd81c6',
    'ROLE_client','client3','1');

INSERT INTO type_port ( libelle_type_port) VALUES
('USB 2.0'),
('USB 3.0'),
('USB-C'),
( 'Thunderbolt');

INSERT INTO cle_usb (id_cle_usb, nom_cle, prix_cle, stock, id_type_port, id_couleur, photo_cle, description_cle, marque, fournisseur) VALUES
(NULL, 'Corsair High Speed and Reliability USB', '18.99', 10, 1, 2, 'corsair_high_speed_and_reliability_usb.jpg', 'Haute vitesse et fiabilité à toute épreuve', 'Corsair', 'LDLC'),
(NULL, 'Kingston High Performance Compact USB', '15.99', 10, 2, 1, 'kingston_high_performance_compact_usb.jpg', 'La performance dans un format compact et léger','Kingston', 'LDLC'),
(NULL, 'Sandisk Elegant and High Performance USB', '23.99', 10, 3, 3, 'sandisk_elegant_and_high_performance_usb.jpg', 'Élégante et performante', 'Sandisk', 'LDLC'),
(NULL, 'Kingston Total Security USB', '32.99', 10, 4, 1, 'kingston_total_security_usb.jpg', 'Une sécurité totale', 'Kingston', 'LDLC'),
(NULL, 'Corsair Secure USB 3.0', '12.99', 10, 1, 2, 'corsair_secure_3.0_usb.jpg', 'La clé USB 3.0 sécurisée de Corsair', 'Corsair', 'LDLC'),
(NULL, 'Silicon Ultra-Fast Transfer and Share', '17.99', 10, 2, 2, 'silicon_ultra-fast_transfer_and_share.jpg', 'Il n’a jamais été aussi simple qu’avec cette clé ultra-rapide de transférer, copier, et partager', 'Silicon', 'LDLC'),
(NULL, 'Sandisk USB Type C Reversible Connector', '24.99', 10, 3, 2, 'sandisk_usb_type_c_reversible_connector.jpg', 'Clé USB avec connecteur USB type C réversible', 'Sandisk', 'LDLC'),
(NULL, 'Corsair USB Built to Last', '31.99', 10, 4, 1, 'corsair_usb_built_to_last.jpg', 'Une clé USB à toute épreuve', 'Corsair', 'LDLC'),
(NULL, 'Kingston High Performance USB', '13.99', 10, 1, 1, 'kingston_high_performance_usb.jpg', 'Clé USB hautes performances', 'Kingston', 'LDLC'),
(NULL, 'Silicon More, Faster, and Secure', '27.99', 10, 2, 3, 'silicon_more_faster_and_secure.jpg', 'Faites en plus, plus rapidement, et en toute sécurité', 'Silicon', 'LDLC'),
(NULL, 'Sandisk USB Easy and Simple Data Save', '11.99', 10, 3, 3, 'sandisk_usb_easy_and_simple_data_save.jpg', 'Enregistrez vos données facilement et simplement.', 'Sandisk', 'LDLC'),
(NULL, 'Kingston Secure Data USB', '18.99', 10, 4, 4, 'kingston_secure_data_usb.jpg', 'Données sécurisées avec Kingston', 'Kingston', 'LDLC'),
(NULL, 'Sandisk USB Data Store and Transport', '25.99', 10, 1, 4, 'sandisk_usb_data_store_and_transport.jpg', 'Stockez et transportez vos fichiers', 'Sandisk', 'LDLC'),
(NULL, 'Kingston Compact and Efficient USB', '16.99', 10, 2, 4, 'kingston_compact_and_efficient_usb.jpg', 'Clé USB compacte et efficace', 'Kingston', 'LDLC'),
(NULL, 'Kingston Secure Data USB', '17.99', 10, 2, 4, 'kingston_secure_data_usb.jpg', 'Données sécurisées avec Kingston', 'Kingston', 'LDLC');

INSERT INTO commentaire(id_utilisateur, id_cle_usb, date_publication, commentaire, valider) VALUES
(1,1,'2022-01-01 00:00:00', 'Johann Bitardoooooo', 1),
(2,1,'2022-03-15 13:45:30', 'Je suis Jean Valjean', 1),
(2,1,'2022-03-15 13:47:30', 'Commentaire non validé', 0),
(3,2,'2022-04-02 10:15:20', 'Super clé USB !', 1),
(1,2,'2022-05-11 16:30:45', 'J ai perdu ma clé USB :( ', 0),
(4,3,'2022-06-05 21:00:00', 'Très utile pour mes cours', 1),
(2,4,'2022-06-25 09:45:00', 'Je la recommande vivement !', 1),
(3,4,'2022-06-28 14:20:30', 'Je suis satisfait de mon achat', 1),
(4,4,'2022-07-02 17:30:15', 'Je n ai pas réussi à la faire fonctionner', 0),
(2,5,'2022-07-07 11:55:00', 'Elle est un peu lente', 1),
(3,5,'2022-07-12 08:00:00', 'Je l utilise pour stocker mes photos', 1),
(1,6,'2022-07-16 14:30:00', 'Bonne qualité, petit prix', 1),
(4,7,'2022-07-22 19:45:00', 'Je l ai achetée pour mes présentations', 1),
(1,8,'2022-08-01 08:00:00', 'Je l utilise pour stocker mes documents', 1),
(3,8,'2022-08-05 14:15:00', 'Je suis content de mon achat', 1),
(1, 9, '2022-08-09 11:30:00', 'Elle est rapide et fiable', 1),
(2, 9, '2022-08-09 13:15:00', 'J aime beaucoup son design', 1),
(3, 9, '2022-08-10 09:30:00', 'Je l ai offerte en cadeau, la personne est ravie', 1),
(4, 10, '2022-08-15 16:00:00', 'Bonne qualité, bon prix', 1),
(1, 10, '2022-08-18 09:00:00', 'Je la recommande', 1),
(2, 10, '2022-08-20 10:30:00', 'Je ne suis pas déçu de mon achat', 1),
(3, 11, '2022-08-25 15:00:00', 'Elle est très pratique pour transporter mes fichiers', 1),
(4, 11, '2022-08-27 12:30:00', 'J ai eu un problème de compatibilité avec mon ordinateur', 0),
(1, 11, '2022-08-30 08:00:00', 'Elle est légère et compacte', 1),
(2, 12, '2022-09-02 10:00:00', 'Elle fonctionne parfaitement bien', 1),
(3, 12, '2022-09-05 14:00:00', 'Je la recommande à mes amis', 1),
(4, 12, '2022-09-08 18:00:00', 'Elle est très facile à utiliser', 1),
(1, 13, '2022-09-12 09:00:00', 'J\'ai perdu la mienne, j\'en ai acheté une autre', 1),
(2, 13, '2022-09-14 11:30:00', 'Je ne suis pas fan de son design', 1),
(3, 13, '2022-09-17 16:00:00', 'Elle est robuste et résistante', 1),
(4, 1, '2022-09-20 19:00:00', 'Je suis très satisfait de cette clé USB', 1),
(1, 2, '2022-09-22 11:00:00', 'Je l ai achetée pour mon travail, elle est très pratique', 1),
(2, 3, '2022-09-25 14:00:00', 'Elle est rapide et performante', 1),
(3, 4, '2022-09-28 17:00:00', 'Je l ai achetée pour mes études, elle est très utile', 1),
(4, 5, '2022-10-01 12:00:00', 'Elle est très pratique pour stocker mes photos', 1);


INSERT INTO note(id_utilisateur, id_cle_usb, note) VALUES
(1,1,4),
(2,1,3),
(3,1,5),
(4,2,2),
(2,3,4),
(1,4,3),
(3,5,5),
(4,6,1),
(2,7,4),
(1,8,2),
(3,9,3),
(4,10,5),
(2,11,4),
(1,12,1),
(3,13,3),
(4,1,5),
(2,2,2),
(1,3,4),
(3,4,3),
(4,5,2),
(1, 6, 5),
(3, 8, 1),
(4, 9, 4),
(2, 10, 2);

CREATE TABLE adresse(
   id_adresse INT AUTO_INCREMENT,
   nom_adresse VARCHAR(50),
   rue VARCHAR(50),
   code_postal INT,
   ville VARCHAR(50),
   date_utilisation DATE,
   est_valide tinyint(1),
   id_utilisateur INT NOT NULL,
   PRIMARY KEY(id_adresse),
   FOREIGN KEY(id_utilisateur) REFERENCES utilisateur(id_utilisateur)
);

INSERT INTO adresse (nom_adresse, rue, code_postal, ville, date_utilisation, est_valide, id_utilisateur)
VALUES
    ('Maison', '1 rue de la Paix', 75001, 'Paris', '2022-01-01',1 , 1),
    ('Bureau', '10 avenue des Champs-Elysées', 75008, 'Paris', '2022-02-15',1 , 1),
    ('Maison', '5 rue de la Gare', 69001, 'Lyon', '2022-03-31',1 , 2);


CREATE TABLE commande(
    id_commande INT AUTO_INCREMENT,
    date_commande DATE NOT NULL,
    id_etat INT NOT NULL,
    id_utilisateur INT NOT NULL,
    id_adresse_facturation INT,
    id_adresse_livraison INT,
    PRIMARY KEY(id_commande),
    FOREIGN KEY(id_etat) REFERENCES etat(id_etat),
    FOREIGN KEY(id_utilisateur) REFERENCES utilisateur(id_utilisateur),
    FOREIGN KEY(id_adresse_facturation) REFERENCES adresse(id_adresse),
    FOREIGN KEY(id_adresse_livraison) REFERENCES adresse(id_adresse)
);

INSERT INTO commande(date_commande, id_etat, id_utilisateur) VALUES
('2021-02-01', 1, 2),
('2022-02-01', 1, 2),
('2023-01-01', 4, 3),
('2022-01-01', 4, 3);

CREATE TABLE ligne_commande(
    id_cle_usb INT,
    id_commande INT,
    prix DECIMAL(7, 2),
    quantite INT,
    PRIMARY KEY (id_cle_usb, id_commande),
    FOREIGN KEY (id_cle_usb) REFERENCES cle_usb (id_cle_usb),
    FOREIGN KEY (id_commande) REFERENCES commande (id_commande)
);

CREATE TABLE ligne_panier(
    id_cle_usb INT,
    id_utilisateur INT,
    quantite INT,
    date_ajout DATE,
    PRIMARY KEY(id_cle_usb, id_utilisateur),
    FOREIGN KEY(id_cle_usb) REFERENCES cle_usb(id_cle_usb),
    FOREIGN KEY(id_utilisateur) REFERENCES utilisateur(id_utilisateur)
);


INSERT INTO ligne_commande(id_cle_usb, id_commande, prix, quantite) VALUES
(1, 1, 50.00, 1),
(2, 1, 60.00, 2),
(3, 2, 70.00, 3),
(4, 2, 80.00, 4),
(1, 3, 12.00, 1),
(1, 4, 13.00, 1);

INSERT INTO ligne_panier(id_cle_usb, id_utilisateur, quantite, date_ajout) VALUES
(1, 1, 1, '2022-01-01'),
(2, 1, 2, '2022-02-01'),
(3, 2, 3, '2022-03-01'),
(4, 2, 4, '2022-04-01');

INSERT INTO adresse (nom_adresse, rue, code_postal, ville, date_utilisation, est_valide, id_utilisateur) VALUES
('Adresse 1', 'Rue des Lilas', '75001', 'Paris', '2022-01-01', 1, 1),
('Adresse 2', 'Rue de la Paix', '69002', 'Lyon', '2022-01-02', 1, 2),
('Adresse 3', 'Rue des Champs', '33000', 'Bordeaux', '2022-01-03', 1, 1),
('Adresse 4', 'Avenue des Ternes', '75017', 'Paris', '2022-01-04', 0, 3),
('Adresse 5', 'Rue du Bac', '75007', 'Paris', '2022-01-05', 1, 2),
('Adresse 6', 'Rue du Commerce', '69006', 'Lyon', '2022-01-06', 1, 1);

INSERT INTO commande (date_commande, id_etat, id_utilisateur, id_adresse_facturation, id_adresse_livraison) VALUES
('2022-01-01', 1, 1, 1, 1),
('2022-01-02', 1, 2, 2, 2),
('2022-01-03', 2, 1, 3, 3),
('2022-01-04', 3, 3, 1, 4),
('2022-01-05', 2, 2, 2, 5),
('2022-01-06', 1, 1, 3, 6),
('2022-01-07', 1, 1, 1, 1),
('2022-01-08', 2, 2, 2, 2),
('2022-01-09', 3, 3, 1, 4),
('2022-01-10', 1, 1, 3, 6);

CREATE TABLE historique(
   id_utilisateur INT,
   id_cle_usb INT,
   date_consultation DATE,
   PRIMARY KEY(Id_utilisateur, id_cle_usb, date_consultation),
   FOREIGN KEY(Id_utilisateur) REFERENCES utilisateur(Id_utilisateur),
   FOREIGN KEY(id_cle_usb) REFERENCES cle_usb(id_cle_usb)
);

CREATE TABLE liste_envie(
   id_utilisateur INT,
   id_cle_usb INT,
   date_update DATE,
   PRIMARY KEY(id_utilisateur, id_cle_usb, date_update),
   FOREIGN KEY(id_utilisateur) REFERENCES utilisateur(Id_utilisateur),
   FOREIGN KEY(id_cle_usb) REFERENCES cle_usb(id_cle_usb)
);

INSERT INTO liste_envie VALUES (2,1,'2023-04-02');

INSERT INTO historique VALUES (2,1,'2023-04-02');