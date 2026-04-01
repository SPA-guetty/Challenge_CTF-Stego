# CTF Stéganoob 🔒

Un site web de CTF simple avec des challenges de stéganographie.

## Fonctionnalités

✅ **Interface moderne et réactive** - Design cyberpunk avec dégradés et animations
✅ **Protection anti-bruteforce** - 3 tentatives sans cooldown, puis 10s d'attente
✅ **Système de résolution** - Les boxes deviennent vertes quand un flag est résolu
✅ **Persistance locale** - Les challenges résolus sont sauvegardés dans le localStorage
✅ **Backend simple** - Flask pour la vérification des flags

## Installation et Démarrage

### 1. Installer les dépendances

Si vous n'avez pas encore activé la venv:
```bash
source .venv/bin/activate
```

Puis installer Flask:
```bash
pip install -r requirements.txt
```

### 2. Lancer le serveur

```bash
python backend.py
```

Le serveur démarre par défaut sur `http://localhost:5000`

### 3. Accéder à l'application

Ouvrez votre navigateur et allez à: **http://localhost:5000**

## Flags pour les Challenges

Les flags actuels sont:

1. **Pixels Cachés** - `FLAG{hidden_in_pixels}`
2. **Technique LSB** - `FLAG{lsb_technique}`
3. **Métadonnées EXIF** - `FLAG{metadata_secret}`
4. **Stéganographie Audio** - `FLAG{audio_encoded}`
5. **Fichier Polyglotte** - `FLAG{polyglot_file}`

## Mécanisme Anti-Bruteforce

- **3 tentatives libres** - Pas de cooldown pour les 3 premières tentatives
- **Après 3 tentatives** - Cooldown de 10 secondes avant de pouvoir réessayer
- **Reset après succès** - Le compteur remet à zéro si vous trouvez le bon flag
- **Par IP** - Les limites sont appliquées par adresse IP du client

## Architecture

```
/
├── backend.py              # Serveur Flask
├── requirements.txt        # Dépendances Python
├── templates/
│   └── index.html         # Page HTML principale
└── static/
    ├── style.css          # Styles (design cyberpunk)
    └── script.js          # Logique client (gestion des challenges)
```

## Fichiers Importants

- **backend.py** - Contient l'API et la logique anti-bruteforce
- **templates/index.html** - La page HTML servie par Flask
- **static/script.js** - Gestion des interactions et localStorage pour les challenges résolus

## Personnalisation

### Ajouter des challenges

Modifiez le dictionnaire `FLAGS` dans `backend.py`:

```python
FLAGS = {
    "your_id": "FLAG{your_flag}",
    # ...
}
```

Et ajoutez les challenges dans la fonction `get_challenges()`:

```python
challenges = [
    {
        "id": "your_id",
        "title": "Votre titre",
        "description": "Votre description"
    },
    # ...
]
```

### Modifier les limites de sécurité

Dans `backend.py`:

```python
MAX_ATTEMPTS = 3           # Nombre de tentatives avant cooldown
COOLDOWN_SECONDS = 10      # Durée du cooldown en secondes
```

## Notes

- Les données des challenges résolus sont stockées dans le **localStorage du navigateur**
- Aucune base de données n'est utilisée pour simplifier le projet
- Le backend vérifie les flags en ignorant la casse (FLAG{...} = flag{...})
- C'est un excellent exercice pour apprendre Flask + HTML/CSS/JS !

Bon CTF! 🎯
