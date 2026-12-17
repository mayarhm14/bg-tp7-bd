# Cours Slide 97 : importation de Flask et render_template ; Cours Slide 108 / TP7 Slide 33 : importation de redirect
from flask import Flask, render_template, request, redirect
# Cours Slide 98 / TP7 Slide 33 : importation du connecteur Flask_MySQL
from flaskext.mysql import MySQL

# Cours Slide 97 / TP7 Slide 33 (Step 1) : initialisation de l'application Flask
app = Flask(__name__)

# Cours Slide 99 / TP7 Slide 33 (Step 2) : création de l'instance du connecteur MySQL
mysql = MySQL()

# Cours Slides 101-102 / TP7 Slide 2 et Slide 33 (Step 4) : configuration de la connexion MySQL (db_persons)
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'
app.config['MYSQL_DATABASE_DB'] = 'db_persons'

# Cours Slide 100 / TP7 Slide 33 (Step 3) : initialisation du connecteur avec la configuration Flask
mysql.init_app(app)


# Cours Slide 103 / TP7 Slide 44 : route "/" de lecture (READ) des personnes
@app.route('/')
def index():
    # Cours Slide 103 / TP7 Slide 44 : connexion à la base de données et création du curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    # Cours Slides 41, 46, 103 / TP7 Slide 44 : exécution de la requête SQL SELECT
    cursor.execute("SELECT * FROM Person")

    # Cours Slide 103 / TP7 Slide 44 : récupération de toutes les lignes sous forme de tuples
    data = cursor.fetchall()

    # Cours Slide 103 / TP7 Slide 44 : fermeture du curseur et de la connexion
    cursor.close()
    conn.close()

    # Cours Slide 103 / TP7 Slide 44 : envoi des données vers index.html
    return render_template('index.html', data=data)


# TP7 Slide 32 : route affichant le formulaire d'insertion
@app.route('/formAdd')
def formAdd():
    return render_template('formAdd.html')


# Cours Slides 108, 112 / TP7 Slide 33 : route d'insertion (CREATE) en base de données
@app.route('/addPerson', methods=['POST'])
def addPerson():
    # Cours Slide 108 / TP7 Slide 33 : récupération des données du formulaire (valNom, valPrenom, valPoints)
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    # Cours Slide 108 / TP7 Slide 33 : connexion à la base de données
    conn = mysql.connect()

    # Cours Slide 108 / TP7 Slide 33 : création du curseur
    cursor = conn.cursor()

    # TP7 Slide 33 : récupération du max(id) pour calculer l'identifiant de la prochaine insertion (max_ID + 1)
    cursor.execute("SELECT MAX(id) FROM Person")
    max_ID = cursor.fetchall()[0][0]
    new_ID = max_ID + 1

    # Cours Slides 42, 46, 108 / TP7 Slide 33 : exécution de la requête SQL INSERT INTO Person
    cursor.execute(
        "INSERT INTO Person (id, nom, prenom, points) VALUES (%s, %s, %s, %s)",
        (new_ID, nom, prenom, points)
    )

    # Cours Slide 108 / TP7 Slide 33 : confirmation de la requête et fermeture du curseur
    conn.commit()
    cursor.close()
    conn.close()

    # TP7 Slide 33 : redirection vers le formulaire /formAdd
    return redirect('/formAdd')


# TP7 Slide 36 : route affichant le formulaire de mise à jour
@app.route('/formUpdate')
def formUpdate():
    return render_template('formUpdate.html')


# Cours Slide 112 / TP7 Slide 37 : route de mise à jour (UPDATE) d'une ligne
@app.route('/updatePerson', methods=["POST"])
def doUpdatePerson():
    # TP7 Slides 36 et 37 : récupération des données du formulaire (valId, valNom, valPrenom, valPoints)
    id = request.form['valId']
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    # TP7 Slide 37 : connexion à la base de données et création du curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    # Cours Slides 44, 46 / TP7 Slide 37 : exécution de la requête SQL UPDATE Person SET ... WHERE id = ...
    cursor.execute(
        "UPDATE Person SET nom=%s, prenom=%s, points=%s WHERE id=%s",
        (nom, prenom, points, id)
    )

    # TP7 Slide 37 : confirmation de la requête et fermeture du curseur
    conn.commit()
    cursor.close()
    conn.close()

    # TP7 Slide 37 : redirection vers /formUpdate
    return redirect('/formUpdate')


# TP7 Slide 40 : route affichant le formulaire de suppression
@app.route('/formDelete')
def formDelete():
    return render_template('formDelete.html')


# Cours Slide 112 / TP7 Slide 41 : route de suppression (DELETE) d'une ligne
@app.route('/deletePerson', methods=["POST"])
def deletePerson():
    # TP7 Slides 40 et 41 : récupération de l'ID depuis le champ valId
    id = request.form['valId']

    # TP7 Slide 41 : connexion à la base de données et création du curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    # Cours Slides 43, 46 / TP7 Slide 41 : exécution de la requête SQL DELETE FROM Person WHERE id = ...
    cursor.execute(
        "DELETE FROM Person WHERE id=%s",
        (id,)
    )

    # Cours Slide 108 : confirmation de la requête et fermeture du curseur
    conn.commit()
    cursor.close()
    conn.close()

    # TP7 Slide 41 : redirection vers /formDelete
    return redirect('/formDelete')


# Cours Slide 97 / TP7 Slide 32 : lancement du serveur Flask sur le port 5000 en mode debug
if __name__ == '__main__':
    app.run(port=5000, debug=True)