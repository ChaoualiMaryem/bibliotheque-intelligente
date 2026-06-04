# 📚 Bibliothèque Intelligente avec Chatbot IA

Application Python de gestion de bibliothèque avec CRUD complet et chatbot IA (Gemini).

---

## 🗂️ Structure du projet

```
bibliotheque_intelligente/
├── backend/
│   ├── app.py                  ← Point d'entrée Flask
│   ├── database.py             ← Config SQLite
│   ├── seeder.py               ← Données de démo (~50 livres)
│   ├── models/
│   │   └── livre.py            ← Modèle SQLAlchemy (tous les champs)
│   └── routes/
│       ├── livres_routes.py    ← CRUD + recherche
│       └── chatbot_routes.py   ← Chatbot Gemini (français)
├── frontend/
│   ├── main.py                 ← Fenêtre principale (grille de cartes)
│   ├── ajouter.py              ← Formulaire d'ajout
│   ├── modifier.py             ← Formulaire de modification
│   ├── supprimer.py            ← Suppression avec confirmation
│   └── chatbot_ui.py           ← Interface chatbot en bulles
├── .env                        ← Clé API Gemini (à remplir)
└── requirements.txt
```

---

## ⚙️ Installation

```bash
pip install -r requirements.txt
```

---

## 🔑 Configuration API Gemini

1. Obtenez une clé gratuite sur https://ai.google.dev
2. Éditez le fichier `.env` :

```
GEMINI_API_KEY=votre_clé_ici
```

---

## 🚀 Lancement

**Terminal 1 — Backend Flask :**
```bash
cd backend
python app.py
```
> Le serveur démarre sur http://127.0.0.1:5000
> La base de données SQLite est créée automatiquement avec ~50 livres de démo.

**Terminal 2 — Frontend CustomTkinter :**
```bash
cd frontend
python main.py
```

---

## 📋 Fonctionnalités

### CRUD des Livres
| Opération | Détail |
|-----------|--------|
| ➕ Ajouter | Formulaire complet avec tous les champs requis |
| 👁️ Afficher | Grille de cartes avec statut coloré |
| ✏️ Modifier | Formulaire pré-rempli, modification de tous les champs |
| 🗑️ Supprimer | Confirmation avant suppression |
| 🔍 Rechercher | Par titre, auteur, catégorie ou ID |

### Champs gérés
- `id_livre` — auto-généré
- `titre` — obligatoire
- `auteur` — obligatoire
- `categorie` — liste déroulante
- `annee_publication`
- `quantite_disponible`
- `statut` — disponible / emprunté / réservé
- `date_retour` — format JJ/MM/AAAA

### Chatbot BIBLIO 🤖
- Répond en **français** avec un ton professionnel et chaleureux
- Consulte la base de données en temps réel
- Gère : disponibilité, recherche par auteur, recommandations
- Affiche les dates de retour pour les livres empruntés
- Interface en bulles de chat, appel API en arrière-plan (pas de freeze)

---

## 🏗️ Technologies

| Couche | Technologie |
|--------|-------------|
| Backend | Flask + SQLAlchemy |
| Base de données | SQLite (intégré à Python) |
| Frontend | CustomTkinter |
| Chatbot IA | Google Gemini (API REST) |
| Communication | HTTP/JSON via `requests` |
