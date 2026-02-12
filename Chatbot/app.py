from flask import Flask, render_template, request, session, flash, url_for, redirect, jsonify
import spacy
from db import Database
import os
import requests
from dotenv import load_dotenv
from deep_translator import GoogleTranslator
from werkzeug.security import generate_password_hash, check_password_hash
from transformers import pipeline
import json 



load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

api_key = os.getenv("TOGETHER_API_KEY")
url = "https://api.together.xyz/v1/chat/completions"

headers = {
    'Authorization': f'Bearer {api_key}',
    'Content-Type': 'application/json'
}

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        parola = request.form["parola"]
        parola_hash = generate_password_hash(parola)

        db = Database()
        db.connect()
        try:
            db.execute_query("INSERT INTO Utilizatori (username, parola_hash) VALUES (%s, %s)", (username, parola_hash))
            flash("Cont creat cu succes!", "success")
        except:
            flash("Eroare: acest username există deja.", "danger")
        finally:
            db.close()

        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        parola = request.form["parola"]

        db = Database()
        db.connect()
        result = db.execute_query("SELECT * FROM Utilizatori WHERE username = %s", (username,))
        db.close()

        if result and check_password_hash(result[0]["parola_hash"], parola):
            session["user_id"] = result[0]["id"]
            session["username"] = result[0]["username"]
            flash("Logare reușită!", "success")
            return redirect(url_for("home"))
        else:
            flash("Date de autentificare incorecte.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Ai fost delogat.", "info")
    return redirect(url_for("login"))

@app.route("/home")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))

    db = Database()
    db.connect()

    sold = 0
    moneda = "RON"
    tranzactii = []

    try:
        sold_data = db.execute_query("""
            SELECT sold, moneda 
            FROM Conturi 
            WHERE user_id = %s 
            LIMIT 1
        """, (session["user_id"],))

        if sold_data:
            sold = sold_data[0]["sold"]
            moneda = sold_data[0]["moneda"]

        tranzactii = db.execute_query("""
            SELECT tip_tranzactie, suma, data_tranzactie 
            FROM Tranzactii 
            WHERE user_id = %s 
            ORDER BY data_tranzactie DESC 
            LIMIT 3
        """, (session["user_id"],))

    finally:
        db.close()

    return render_template("home.html", 
                           username=session["username"], 
                           sold=sold, 
                           moneda=moneda, 
                           tranzactii=tranzactii)



def get_mixtral_response(mesaj):
    mesaj_en = GoogleTranslator(source='auto', target='en').translate(mesaj)
    payload = {
        "model": "mistralai/Mixtral-8x7B-Instruct-v0.1",
        "messages": [
            {"role": "system", "content": "You are a helpful banking assistant. Answer clearly and politely, like a human financial advisor."},
            {"role": "user", "content": mesaj_en}
        ],
        "temperature": 0.7,
        "max_tokens": 300
    }
    try:
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code == 200:
            data = response.json()
            english_response = data['choices'][0]['message']['content'].strip()
            romanian = GoogleTranslator(source='auto', target='ro').translate(english_response)
            return romanian
        else:
            return f"Eroare API: {response.status_code} - {response.text}"
    except Exception as e:
        return f"A apărut o eroare: {str(e)}"
        
def eval_response_quality(raspuns, sursa="LLM"):
    lungime = len(raspuns)
    punctuatie = 1 if raspuns.endswith(('.', '!', '?')) else 0
    incredere = 1 if sursa == "DB" else 0.5  

    scor = ((lungime / 300) + punctuatie + incredere) / 3
    scor = round(min(scor, 1.5), 2)
    return {
        "scor_calitate": scor,
        "sursa": sursa,
        "notificare": "Răspuns generat de chatbot AI." if sursa == "LLM" else "Răspuns bazat pe date reale din cont."
    }

def local_quality_score(raspuns):
    try:
        result = quality_classifier(raspuns)
        label = result[0]['label']  
        score = int(label[0])
        return score
    except Exception as e:
        print("Eroare scor local:", e)
        return 3  

def detect_intent(mesaj: str, url: str, headers: dict):
    payload = {
        "model": "mistralai/Mixtral-8x7B-Instruct-v0.1",
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an intent classifier for a banking assistant.\n"
                    "Return ONLY a JSON object like this:\n"
                    "{\"intent\": \"sold | tranzactii | imprumut | dobanda | plata | card | extras | economii | investitii | asigurare | ai\"}\n"
                    "Return ONLY the JSON. No text."
                )
            },
            {
                "role": "user",
                "content": mesaj
            }
        ],
        "temperature": 0.0,
        "max_tokens": 40
    }

    try:
        response = requests.post(url, headers=headers, json=payload)

        if response.status_code != 200:
            return "ai"

        data = response.json()
        text = data["choices"][0]["message"]["content"].strip()

        parsed = json.loads(text)
        return parsed.get("intent", "ai")

    except Exception:
        return "ai"



nlp = spacy.load("en_core_web_sm")
db = Database()
quality_classifier = pipeline("text-classification", model="nlptown/bert-base-multilingual-uncased-sentiment")


@app.route("/")
def main():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("index.html")

@app.route("/get", methods=["GET", "POST"])
def get_chatbot_response():
    mesaj = request.args.get('userMessage').lower()
    intent = detect_intent(mesaj, url, headers)

    db.connect()
    try:
        if "salut" in mesaj or "bună" in mesaj or "buna" in mesaj:
            raspuns = (
                "Cum te pot ajuta astăzi? "
                "Poți întreba despre soldul contului, împrumuturi, dobânzi, plăți programate și altele."
            )
            scor_info = eval_response_quality(raspuns, sursa="LLM")
            return jsonify({"raspuns": raspuns, "scor": scor_info["scor_calitate"], "notificare": scor_info["notificare"]})

        if intent == "sold":
            query = "SELECT sold, moneda FROM Conturi LIMIT 1"
            result = db.execute_query(query)
            if result:
                raspuns = f"Soldul tău actual este {result[0]['sold']} {result[0]['moneda']}."
                scor_info = eval_response_quality(raspuns, sursa="DB")
                return jsonify({"raspuns": raspuns, "scor": scor_info["scor_calitate"], "notificare": scor_info["notificare"]})

        if intent == "tranzactii":
            query = "SELECT id_tranzactie, suma, tip_tranzactie, data_tranzactie FROM Tranzactii"
            result = db.execute_query(query)
            if result:
                lista = "\n".join([
                    f"ID: {tr['id_tranzactie']}, Tip: {tr['tip_tranzactie']}, Sumă: {tr['suma']} RON, Data: {tr['data_tranzactie']}"
                    for tr in result
                ])
                raspuns = f"Tranzacțiile tale recente sunt:\n{lista}"
                scor_info = eval_response_quality(raspuns, sursa="DB")
                return jsonify({"raspuns": raspuns, "scor": scor_info["scor_calitate"], "notificare": scor_info["notificare"]})

        if intent == "imprumut":
            query = "SELECT tip_imprumut, suma, dobanda, statut FROM Imprumuturi LIMIT 1"
            result = db.execute_query(query)
            if result:
                i = result[0]
                raspuns = (
                    f"Ai un împrumut de tip {i['tip_imprumut']} în valoare de {i['suma']} RON, "
                    f"cu o dobândă de {i['dobanda']}%. Statut: {i['statut']}."
                )
                scor_info = eval_response_quality(raspuns, sursa="DB")
                return jsonify({"raspuns": raspuns, "scor": scor_info["scor_calitate"], "notificare": scor_info["notificare"]})

        if intent == "dobanda":
            query = "SELECT dobanda FROM Dobanzi LIMIT 1"
            result = db.execute_query(query)
            if result:
                raspuns = f"Dobânda pentru contul de economii este {result[0]['dobanda']}% pe an."
                scor_info = eval_response_quality(raspuns, sursa="DB")
                return jsonify({"raspuns": raspuns, "scor": scor_info["scor_calitate"], "notificare": scor_info["notificare"]})

        if intent == "plata":
            query = "SELECT suma, data_plata, descriere, statut FROM PlatiProgramate LIMIT 1"
            result = db.execute_query(query)
            if result:
                p = result[0]
                raspuns = (
                    f"Ai o plată programată de {p['suma']} RON pe data de {p['data_plata']}. "
                    f"Descriere: {p['descriere']} | Statut: {p['statut']}."
                )
                scor_info = eval_response_quality(raspuns, sursa="DB")
                return jsonify({"raspuns": raspuns, "scor": scor_info["scor_calitate"], "notificare": scor_info["notificare"]})

        if intent == "card":
            query = "SELECT tip_card, numar_card, data_expirare, statut FROM CarduriCredit"
            result = db.execute_query(query)
            if result:
                lista = "\n".join([
                    f"Tip: {c['tip_card']}, Număr: ****{c['numar_card'][-4:]}, Expiră: {c['data_expirare']}, Statut: {c['statut']}"
                    for c in result
                ])
                raspuns = f"Cardurile tale active:\n{lista}"
                scor_info = eval_response_quality(raspuns, sursa="DB")
                return jsonify({"raspuns": raspuns, "scor": scor_info["scor_calitate"], "notificare": scor_info["notificare"]})

        if intent == "extras":
            query = "SELECT data_extras, suma_restanta FROM ExtrasCont ORDER BY data_extras DESC LIMIT 1"
            result = db.execute_query(query)
            if result:
                e = result[0]
                raspuns = (
                    f"Ultimul extras de cont este din {e['data_extras']} "
                    f"cu o sumă restantă de {e['suma_restanta']} RON."
                )
                scor_info = eval_response_quality(raspuns, sursa="DB")
                return jsonify({"raspuns": raspuns, "scor": scor_info["scor_calitate"], "notificare": scor_info["notificare"]})

        if intent == "economii":
            query = "SELECT sold, moneda FROM Economii LIMIT 1"
            result = db.execute_query(query)
            if result:
                raspuns = f"Soldul contului de economii este {result[0]['sold']} {result[0]['moneda']}."
                scor_info = eval_response_quality(raspuns, sursa="DB")
                return jsonify({"raspuns": raspuns, "scor": scor_info["scor_calitate"], "notificare": scor_info["notificare"]})

        if intent == "investitii":
            query = "SELECT tip_investitie, valoare_curenta FROM Investitii"
            result = db.execute_query(query)
            if result:
                lista = "\n".join([f"Tip: {i['tip_investitie']} | Valoare: {i['valoare_curenta']} RON" for i in result])
                raspuns = f"Investițiile tale:\n{lista}"
                scor_info = eval_response_quality(raspuns, sursa="DB")
                return jsonify({"raspuns": raspuns, "scor": scor_info["scor_calitate"], "notificare": scor_info["notificare"]})

        if intent == "asigurare":
            query = "SELECT tip_polita, suma_acoperita, data_expirare FROM Asigurari"
            result = db.execute_query(query)
            if result:
                a = result[0]
                raspuns = (
                    f"Polița de asigurare: {a['tip_polita']} | Sumă acoperită: {a['suma_acoperita']} RON | "
                    f"Expiră: {a['data_expirare']}"
                )
                scor_info = eval_response_quality(raspuns, sursa="DB")
                return jsonify({"raspuns": raspuns, "scor": scor_info["scor_calitate"], "notificare": scor_info["notificare"]})

    finally:
        db.close()


    raspuns = get_mixtral_response(mesaj)
    scor_info = eval_response_quality(raspuns, sursa="LLM")
    return jsonify({"raspuns": raspuns, "scor": scor_info["scor_calitate"], "notificare": scor_info["notificare"]})


if __name__ == "__main__":
    app.run(debug=True)