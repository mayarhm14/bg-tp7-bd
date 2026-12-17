# Slide 97 : importation de Flask et render_template ; Slide 108 : importation de redirect
from flask import Flask, render_template, request, redirect, url_for
# Slide 98 : importation du connecteur Flask_MySQL (flaskext.mysql -> MySQL)
from flaskext.mysql import MySQL

# Slide 97 : création du serveur Web Flask
app = Flask(__name__)

# Slides 101 et 102 : configuration du connecteur MySQL (host, port 3306, user, password, db_persons)
app.config["MYSQL_DATABASE_HOST"] = "localhost"
app.config["MYSQL_DATABASE_PORT"] = 3306
app.config["MYSQL_DATABASE_USER"] = "root"
app.config["MYSQL_DATABASE_PASSWORD"] = "pass_root"
app.config["MYSQL_DATABASE_DB"] = "db_persons"

# Slide 99 : création d'une instance du connecteur Flask_MySQL
mysql = MySQL()
# Slide 100 : initialisation du connecteur avec la configuration de l'application Flask
mysql.init_app(app)

app.jinja_env.policies["json.dumps_kwargs"] = {"sort_keys": False}


def get_deletable_ids(cursor):
    # Slides 41, 45 et 46 : requête SQL SELECT pour lire les ID dans la table person
    cursor.execute("SELECT id FROM person WHERE id > 1 ORDER BY id")
    return cursor.fetchall()


def get_updatable_ids(cursor):
    # Slides 41, 45 et 46 : requête SQL SELECT pour lire les ID dans la table person
    cursor.execute("SELECT id FROM person WHERE id > 0 ORDER BY id")
    return cursor.fetchall()


def format_total_points(persons):
    total = sum(person["points"] for person in persons)
    return int(total) if total == int(total) else total


# Slides 103 et 112 : route de lecture (READ) qui récupère les données depuis MySQL
@app.route("/")
def index():
    # Slide 103 : connexion à la base de données et création du curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    # Slides 41, 46 et 103 : exécution de la requête SELECT et lecture des tuples via fetchall()
    cursor.execute("SELECT id, nom, prenom, points FROM person ORDER BY id")
    rows = cursor.fetchall()

    persons = [
        {
            "id": row[0],
            "nom": row[1],
            "prenom": row[2],
            "points": row[3],
        }
        for row in rows
    ]

    total_points = format_total_points(persons)

    # Slide 103 : fermeture du curseur
    cursor.close()
    conn.close()

    # Slide 103 : envoi des données vers le template HTML dynamique
    return render_template(
        "index.html",
        persons=persons,
        total_points=total_points,
    )


@app.route("/formAdd")
def form_add():
    return render_template("formAdd.html", error=None)


# Slides 106, 108 et 112 : route d'insertion (CREATE) en base de données
@app.route("/addPerson", methods=["POST"])
def add_person():
    # Slide 108 : récupération des données du formulaire (valNom, valPrenom, valPoints)
    nom = request.form.get("valNom", "").strip()
    prenom = request.form.get("valPrenom", "").strip()

    try:
        points = int(request.form.get("valPoints", ""))
    except ValueError:
        return render_template(
            "formAdd.html",
            error="Les points doivent être un nombre entier.",
        )

    if not nom or not prenom:
        return render_template(
            "formAdd.html",
            error="Le nom et le prénom sont obligatoires.",
        )

    if points < 0 or points > 20:
        return render_template(
            "formAdd.html",
            error="Les points doivent être compris entre 0 et 20.",
        )

    # Slide 108 : connexion à la base de données et création du curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    cursor.execute("SELECT MAX(id) FROM person")
    max_id = cursor.fetchone()[0]
    new_id = (max_id or 0) + 1

    # Slides 42, 45, 46 et 108 : exécution de la requête SQL INSERT INTO person
    cursor.execute(
        "INSERT INTO person (id, nom, prenom, points) VALUES (%s, %s, %s, %s)",
        (new_id, nom, prenom, points),
    )

    # Slide 108 : confirmation de la requête et fermeture du curseur
    conn.commit()
    cursor.close()
    conn.close()

    # Slides 108 et 109 : redirection après insertion
    return redirect(url_for("index"))


@app.route("/formDelete")
def form_delete():
    # Slide 103 : connexion à la base de données et création du curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    ids = get_deletable_ids(cursor)

    cursor.close()
    conn.close()

    return render_template("formDelete.html", ids=ids, error=None)


# Slides 111 et 112 : route de suppression (DELETE)
@app.route("/deletePerson", methods=["POST"])
def delete_person():
    raw_id = request.form.get("valId", "").strip()

    try:
        person_id = int(raw_id)
    except ValueError:
        person_id = None

    # Slide 108 : connexion à la base de données et création du curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    ids = get_deletable_ids(cursor)
    available_ids = [row[0] for row in ids]

    if (
        person_id is None
        or person_id <= 1
        or person_id not in available_ids
    ):
        cursor.close()
        conn.close()

        return render_template(
            "formDelete.html",
            ids=ids,
            error="Choisissez un ID supérieur à 1 qui existe dans le tableau.",
        )

    # Slides 43, 45 et 46 : exécution de la requête SQL DELETE FROM person WHERE id = ...
    cursor.execute("DELETE FROM person WHERE id = %s", (person_id,))

    # Slide 108 : confirmation de la requête et fermeture du curseur
    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for("index"))


@app.route("/formUpdate")
def form_update():
    # Slide 103 : connexion à la base de données et création du curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    ids = get_updatable_ids(cursor)

    cursor.close()
    conn.close()

    return render_template("formUpdate.html", ids=ids, error=None)


# Slides 111 et 112 : route de mise à jour (UPDATE)
@app.route("/updatePerson", methods=["POST"])
def doUpdatePerson():
    # Slide 108 : récupération des données du formulaire (valNom, valPrenom, valPoints)
    raw_id = request.form.get("valId", "").strip()
    nom = request.form.get("valNom", "").strip()
    prenom = request.form.get("valPrenom", "").strip()

    try:
        person_id = int(raw_id)
    except ValueError:
        person_id = None

    try:
        points = int(request.form.get("valPoints", ""))
    except ValueError:
        points = None

    # Slide 108 : connexion à la base de données et création du curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    ids = get_updatable_ids(cursor)
    available_ids = [row[0] for row in ids]

    if (
        person_id is None
        or person_id <= 0
        or person_id not in available_ids
    ):
        cursor.close()
        conn.close()

        return render_template(
            "formUpdate.html",
            ids=ids,
            error="Choisissez un ID supérieur à 0 qui existe dans le tableau.",
        )

    if not nom or not prenom:
        cursor.close()
        conn.close()

        return render_template(
            "formUpdate.html",
            ids=ids,
            error="Le nom et le prénom sont obligatoires.",
        )

    if points is None or points < 0 or points > 20:
        cursor.close()
        conn.close()

        return render_template(
            "formUpdate.html",
            ids=ids,
            error="Les points doivent être un nombre entier entre 0 et 20.",
        )

    # Slides 44, 45 et 46 : exécution de la requête SQL UPDATE person SET ... WHERE id = ...
    cursor.execute(
        """
        UPDATE person
        SET nom = %s, prenom = %s, points = %s
        WHERE id = %s
        """,
        (nom, prenom, points, person_id),
    )

    # Slide 108 : confirmation de la requête et fermeture du curseur
    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for("index"))


@app.route("/dataJson")
def data_json():
    # Slide 103 : connexion à la base de données et lecture des données
    conn = mysql.connect()
    cursor = conn.cursor()

    # Slides 41, 46 et 103 : requête SQL SELECT sur la table person
    cursor.execute("SELECT id, nom, prenom, points FROM person ORDER BY id")
    rows = cursor.fetchall()

    persons = [
        {
            "id": row[0],
            "nom": row[1],
            "prenom": row[2],
            "points": row[3],
        }
        for row in rows
    ]

    json_data = {
        "data": persons,
        "lignes": len(persons),
        "points": format_total_points(persons),
    }

    cursor.close()
    conn.close()

    return render_template("dataJson.html", json_data=json_data)


# Slide 97 : lancement du serveur Flask en mode debug
if __name__ == "__main__":
    app.run(port=5000, debug=True)