from flask import Blueprint, request, jsonify
from datetime import datetime
import os, requests as http_req
from dotenv import load_dotenv
from models.livre import Livre

load_dotenv()

chatbot_bp = Blueprint("chatbot", __name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent"


# ── Helpers ────────────────────────────────────────────────────────────────────

def _formater_catalogue(livres) -> str:
    if not livres:
        return "Aucun livre dans le catalogue."
    lignes = []
    for l in livres:
        statut_emoji = {"disponible": "🟢", "emprunté": "🔴", "réservé": "🟡"}.get(
            l.statut.lower(), "⚪"
        )
        retour = f" | Retour prévu : {l.date_retour}" if l.date_retour else ""
        lignes.append(
            f"• [ID {l.id_livre}] {statut_emoji} \"{l.titre}\" de {l.auteur}"
            f" — Catégorie : {l.categorie} | Année : {l.annee_publication or 'inconnue'}"
            f" | Exemplaires : {l.quantite_disponible} | Statut : {l.statut.upper()}{retour}"
        )
    return "\n".join(lignes)


def _stats(livres) -> str:
    total       = len(livres)
    disponibles = sum(1 for l in livres if l.statut == "disponible")
    empruntes   = sum(1 for l in livres if l.statut == "emprunté")
    reserves    = sum(1 for l in livres if l.statut == "réservé")
    categories  = sorted(set(l.categorie for l in livres))
    auteurs     = sorted(set(l.auteur    for l in livres))
    return (
        f"📊 TOTAL : {total} livres\n"
        f"   🟢 Disponibles : {disponibles}\n"
        f"   🔴 Empruntés   : {empruntes}\n"
        f"   🟡 Réservés    : {reserves}\n\n"
        f"📚 Catégories ({len(categories)}) : {', '.join(categories)}\n"
        f"✍️  Auteurs ({len(auteurs)}) : {', '.join(auteurs)}"
    )


# ── Route POST /chatbot/ ───────────────────────────────────────────────────────

@chatbot_bp.route("/", methods=["POST"])
def chatbot():
    data    = request.get_json() or {}
    message = data.get("message", "").strip()
    if not message:
        return jsonify({"erreur": "Le message est obligatoire"}), 400

    if not GEMINI_API_KEY:
        return jsonify({
            "reponse": "⚠️ Clé API Gemini manquante. Ajoutez GEMINI_API_KEY dans le fichier .env."
        })

    livres          = Livre.query.order_by(Livre.titre).all()
    catalogue_texte = _formater_catalogue(livres)
    stats_texte     = _stats(livres)
    date_jour       = datetime.now().strftime("%d/%m/%Y")

    prompt = f"""Tu es BIBLIO 📚, un assistant bibliothécaire intelligent, chaleureux et professionnel.
Tu travailles à la Bibliothèque Centrale et ton rôle est d'aider les utilisateurs à trouver
des livres, vérifier leur disponibilité, faire des recommandations personnalisées,
et répondre à toute question sur le catalogue.

📅 DATE DU JOUR : {date_jour}

══════════════════════════════════════
📊 STATISTIQUES DU CATALOGUE
══════════════════════════════════════
{stats_texte}

══════════════════════════════════════
📚 CATALOGUE COMPLET DE LA BIBLIOTHÈQUE
══════════════════════════════════════
{catalogue_texte}

══════════════════════════════════════
📜 RÈGLES STRICTES À RESPECTER
══════════════════════════════════════
1. Réponds TOUJOURS en français, avec un ton amical et professionnel.
2. Base-toi UNIQUEMENT sur les données du catalogue ci-dessus. N'invente JAMAIS de livre.
3. Si un livre n'existe pas dans le catalogue, dis-le clairement et suggère des alternatives.
4. Précise toujours le statut avec un emoji : 🟢 DISPONIBLE, 🔴 EMPRUNTÉ, 🟡 RÉSERVÉ.
5. Pour une recherche, donne l'ID, le titre, l'auteur, la catégorie et le statut.
6. Pour une recommandation, propose 2 à 3 livres pertinents du catalogue.
7. Si quantité = 0 ou statut ≠ disponible, préviens et indique la date de retour si elle existe.
8. Formate les dates de retour au format JJ/MM/AAAA.
9. Sois concis : évite les longs paragraphes inutiles.
10. Si l'utilisateur demande par auteur ou catégorie, liste toutes les œuvres correspondantes.

══════════════════════════════════════
❓ QUESTION DE L'UTILISATEUR
══════════════════════════════════════
{message}

RÉPONSE DE BIBLIO :"""

    try:
        url     = f"{GEMINI_URL}?key={GEMINI_API_KEY}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature":     0.3,
                "maxOutputTokens": 800,
                "topP":            0.95,
            },
        }
        resp = http_req.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=30)

        if resp.status_code == 200:
            reponse = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
            return jsonify({"reponse": reponse.strip(), "succes": True})
        else:
            err = resp.json().get("error", {}).get("message", "Erreur inconnue")
            return jsonify({"reponse": f"❌ Erreur API ({resp.status_code}) : {err}"}), 500

    except http_req.exceptions.Timeout:
        return jsonify({"reponse": "❌ Le serveur met trop de temps à répondre. Réessayez."}), 504
    except Exception as e:
        return jsonify({"reponse": f"❌ Erreur : {str(e)}"}), 500
