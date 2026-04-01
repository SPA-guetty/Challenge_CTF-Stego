from flask import Flask, render_template, request, jsonify
import json
from datetime import datetime, timedelta
from collections import defaultdict
import os

app = Flask(__name__, static_folder='static', template_folder='templates')

# Dictionnaire des flags corrects par challenge
FLAGS = {
    "pdf_challenge": "CTF{Code:SHESH}",
    "speech_challenge": "CTF{1922}",
    "mon_idole": "CTF{Lenine}",
    "photo_suspecte": "CTF{Karl_Marx.png}",
    "zip_code": "CTF{Karl_Marx-apatride}",
    "liberte_bonus": "CTF{Отечество}",
    "animal_container": "CTF{singe}",
    "container_content": "CTF{anticonstitutionnellement}",
    "signal_flag1": "CTF{67}",
    "signal_flag2": "CTF{2}",
    "signal_flag3": "CTF{k0mpr0maaat}",
    "signal_flag4": "CTF{!!!}",
    "signal_flag5": "CTF{k0mpr0maaat67!!!}",
    "signal_flag6": "CTF{Sign4l_KGB_kompr0m4}"
}

# Dictionnaire des indices par challenge
HINTS = {
    "pdf_challenge": "Vous avez regardé le contenu du PDF ?",
    "speech_challenge": "Un sifflement désagréable se fait entendre autours des 30 secondes",
    "mon_idole": "C'est de l'or ?",
    "photo_suspecte": "Pourquoi en double ?",
    "zip_code": "Qui a inventé ce qu'on doit ouvrir ? On cherche des infos: Prénom…",
    "liberte_bonus": "Dans le refrain original, qu'est-ce qui est libre ?",
    "animal_container": "Vous êtes sérieux ?",
    "container_content": "Il ne manquerait pas une clé par hasard ?",
    "signal_flag1": "L'outil Stegsolve peut être très utile",
    "signal_flag2": "L'image ne contient pas uniquement des pixels. Certains outils permettent d'analyser sa structure interne et de détecter des données dissimulées.",
    "signal_flag3": "Le fichier audio peut contenir des informations cachées qui ne sont pas forcément audibles directement.",
    "signal_flag4": "Les symboles ne sont pas toujours ce qu'ils semblent être. Essayez de les traduire dans un autre langage.",
    "signal_flag5": "Le Flag 5 correspond au mot de passe permettant d'ouvrir une archive.",
    "signal_flag6": "Une fois l'archive déverrouillée avec le Flag 5, le flag final se trouve à l'intérieur."
}

# Stockage des tentatives et du cooldown (IP -> {"attempts": int, "last_attempt": datetime, "cooldown_until": datetime})
RATE_LIMIT = defaultdict(lambda: {"attempts": 0, "last_attempt": None, "cooldown_until": None})

# Constantes anti-bruteforce
MAX_ATTEMPTS = 3
COOLDOWN_SECONDS = 10

def get_client_ip():
    """Récupère l'IP du client"""
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0]
    return request.remote_addr

def check_rate_limit(client_ip):
    """Vérifie le rate limit, retourne (is_allowed, remaining_time)"""
    now = datetime.now()
    rate_data = RATE_LIMIT[client_ip]
    
    # Si cooldown actif
    if rate_data["cooldown_until"] and now < rate_data["cooldown_until"]:
        remaining = (rate_data["cooldown_until"] - now).total_seconds()
        return False, remaining
    
    # Si cooldown expiré, reset les tentatives
    if rate_data["cooldown_until"] and now >= rate_data["cooldown_until"]:
        rate_data["attempts"] = 0
        rate_data["cooldown_until"] = None
    
    # Si 3 tentatives atteintes, activer cooldown
    if rate_data["attempts"] >= MAX_ATTEMPTS:
        rate_data["cooldown_until"] = now + timedelta(seconds=COOLDOWN_SECONDS)
        remaining = (rate_data["cooldown_until"] - now).total_seconds()
        return False, remaining
    
    return True, 0

def increment_attempts(client_ip):
    """Incrémente le compteur de tentatives"""
    rate_data = RATE_LIMIT[client_ip]
    rate_data["attempts"] += 1
    rate_data["last_attempt"] = datetime.now()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/submit', methods=['POST'])
def submit_flag():
    """Endpoint pour soumettre un flag"""
    client_ip = get_client_ip()
    data = request.get_json()
    
    challenge_id = data.get('challenge_id')
    flag_input = data.get('flag', '').strip()
    
    if not challenge_id or challenge_id not in FLAGS:
        return jsonify({"success": False, "message": "Challenge inexistant"}), 400
    
    # Vérifier rate limit
    is_allowed, remaining_time = check_rate_limit(client_ip)
    if not is_allowed:
        return jsonify({
            "success": False,
            "message": f"Trop de tentatives. Veuillez attendre {remaining_time:.1f}s",
            "cooldown": remaining_time
        }), 429
    
    # Incrémenter les tentatives
    increment_attempts(client_ip)
    
    # Vérifier le flag (case-insensitive mais respect de la structure)
    correct_flag = FLAGS[challenge_id]
    is_correct = flag_input.upper() == correct_flag.upper()
    
    if is_correct:
        # Reset les tentatives après succès
        RATE_LIMIT[client_ip]["attempts"] = 0
        RATE_LIMIT[client_ip]["cooldown_until"] = None
        return jsonify({
            "success": True,
            "message": "🎉 Bien joué! Le flag est correct!"
        })
    else:
        attempts_left = MAX_ATTEMPTS - RATE_LIMIT[client_ip]["attempts"]
        return jsonify({
            "success": False,
            "message": f"❌ Mauvais flag. Tentatives restantes: {attempts_left}",
            "attempts_left": attempts_left
        })

@app.route('/api/challenges', methods=['GET'])
def get_challenges():
    """Endpoint pour récupérer la liste des challenges"""
    challenges = [
        {
            "id": "pdf_challenge",
            "title": "LE PDF",
            "description": "Le pdf de la situation cache un message…",
            "difficulty": "Facile",
            "format": "CTF{message}"
        },
        {
            "id": "speech_challenge",
            "title": "LE SPEECH",
            "description": "Quelque chose cloche avec le speech de Staline",
            "difficulty": "Facile",
            "format": "CTF{message}"
        },
        {
            "id": "mon_idole",
            "title": "LE RED FLAG",
            "description": "Mon idole",
            "difficulty": "Moyen",
            "format": "CTF{nom}"
        },
        {
            "id": "photo_suspecte",
            "title": "Photo suspecte",
            "description": "Une photo a un secret caché...",
            "difficulty": "Moyen",
            "format": "CTF{nom_image.extension}"
        },
        {
            "id": "zip_code",
            "title": "Le code du zip",
            "description": "Quel est le mot de passe pour ouvrir l'archive ?",
            "difficulty": "Moyen",
            "format": "CTF{password}"
        },
        {
            "id": "liberte_bonus",
            "title": "Bonus - Liberté",
            "description": "Dans le refrain, qu'est-ce qui est libre ?",
            "difficulty": "Moyen",
            "format": "CTF{mot_original}"
        },
        {
            "id": "animal_container",
            "title": "THE CONTAINER",
            "description": "Quel est l'animal préféré de la personne ?",
            "difficulty": "Moyen",
            "format": "CTF{animal}"
        },
        {
            "id": "container_content",
            "title": "THE CONTAINER - Contenu",
            "description": "Que cache le container ?",
            "difficulty": "Moyen",
            "format": "CTF{contenu}"
        },
        {
            "id": "signal_flag1",
            "title": "Challenge Signal - Flag 1",
            "description": "Trouver le nombre caché dans le fichier signal.png",
            "difficulty": "Facile",
            "format": "CTF{nombre}"
        },
        {
            "id": "signal_flag2",
            "title": "Challenge Signal - Flag 2",
            "description": "Trouver le nombre d'archives cachées dans l'image",
            "difficulty": "Moyen",
            "format": "CTF{nombre}"
        },
        {
            "id": "signal_flag3",
            "title": "Challenge Signal - Flag 3",
            "description": "Trouver le mot dissimulé dans le fichier audio son.wav",
            "difficulty": "Difficile",
            "format": "CTF{mot}"
        },
        {
            "id": "signal_flag4",
            "title": "Challenge Signal - Flag 4",
            "description": "Retrouver le flag en identifiant l'auteur du fichier PDF",
            "difficulty": "Hardcore",
            "format": "CTF{symboles}"
        },
        {
            "id": "signal_flag5",
            "title": "Challenge Signal - Flag 5",
            "description": "Trouver le mot de passe de la deuxième archive cachée",
            "difficulty": "Expert",
            "format": "CTF{flag3flag1flag4}"
        },
        {
            "id": "signal_flag6",
            "title": "Challenge Signal - Flag 6",
            "description": "Retrouver le flag final contenu dans la deuxième archive protégée",
            "difficulty": "Dieu",
            "format": "CTF{code_final}"
        }
    ]
    return jsonify(challenges)

@app.route('/api/hints/<challenge_id>', methods=['GET'])
def get_hints(challenge_id):
    """Endpoint pour récupérer les indices d'un challenge"""
    if challenge_id not in HINTS:
        return jsonify({"success": False, "message": "Challenge inexistant"}), 404
    
    hint = HINTS[challenge_id]
    return jsonify({
        "success": True,
        "hint": hint
    })

if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000)
