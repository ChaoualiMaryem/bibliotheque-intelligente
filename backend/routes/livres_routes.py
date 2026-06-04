from flask import Blueprint, jsonify, request
from models.livre import Livre, db

livres_bp = Blueprint("livres", __name__)


# ── GET tous les livres ────────────────────────────────────────────────────────
@livres_bp.route("/", methods=["GET"])
def get_tous_les_livres():
    livres = Livre.query.order_by(Livre.id_livre).all()
    return jsonify([l.to_dict() for l in livres])


# ── GET un livre par ID ────────────────────────────────────────────────────────
@livres_bp.route("/<int:id_livre>", methods=["GET"])
def get_livre(id_livre):
    livre = Livre.query.get(id_livre)
    if not livre:
        return jsonify({"erreur": "Livre introuvable"}), 404
    return jsonify(livre.to_dict())


# ── GET recherche (titre / auteur / catégorie / ID) ───────────────────────────
@livres_bp.route("/recherche", methods=["GET"])
def rechercher():
    terme = request.args.get("q", "").strip()
    if not terme:
        return jsonify([])

    like = f"%{terme}%"
    livres = Livre.query.filter(
        db.or_(
            Livre.titre.ilike(like),
            Livre.auteur.ilike(like),
            Livre.categorie.ilike(like),
            db.cast(Livre.id_livre, db.String) == terme,
        )
    ).order_by(Livre.titre).all()

    return jsonify([l.to_dict() for l in livres])


# ── POST ajouter un livre ──────────────────────────────────────────────────────
@livres_bp.route("/", methods=["POST"])
def ajouter_livre():
    data = request.get_json()
    if not data:
        return jsonify({"erreur": "Données JSON manquantes"}), 400

    titre  = (data.get("titre") or "").strip()
    auteur = (data.get("auteur") or "").strip()
    if not titre or not auteur:
        return jsonify({"erreur": "Le titre et l'auteur sont obligatoires"}), 400

    try:
        annee = int(data["annee_publication"]) if data.get("annee_publication") else None
        qte   = int(data.get("quantite_disponible", 1))
    except ValueError:
        return jsonify({"erreur": "Année ou quantité invalide"}), 400

    livre = Livre(
        titre               = titre,
        auteur              = auteur,
        categorie           = (data.get("categorie") or "Non classé").strip(),
        annee_publication   = annee,
        quantite_disponible = qte,
        statut              = (data.get("statut") or "disponible").strip(),
        date_retour         = data.get("date_retour") or None,
    )
    db.session.add(livre)
    db.session.commit()
    return jsonify({"message": "Livre ajouté avec succès !", "id_livre": livre.id_livre}), 201


# ── PUT modifier un livre ──────────────────────────────────────────────────────
@livres_bp.route("/<int:id_livre>", methods=["PUT"])
def modifier_livre(id_livre):
    livre = Livre.query.get(id_livre)
    if not livre:
        return jsonify({"erreur": "Livre introuvable"}), 404

    data = request.get_json() or {}

    livre.titre               = (data.get("titre") or livre.titre).strip()
    livre.auteur              = (data.get("auteur") or livre.auteur).strip()
    livre.categorie           = (data.get("categorie") or livre.categorie).strip()
    livre.statut              = (data.get("statut") or livre.statut).strip()
    livre.date_retour         = data.get("date_retour") or None

    try:
        if data.get("annee_publication") not in (None, ""):
            livre.annee_publication = int(data["annee_publication"])
        if data.get("quantite_disponible") not in (None, ""):
            livre.quantite_disponible = int(data["quantite_disponible"])
    except ValueError:
        return jsonify({"erreur": "Année ou quantité invalide"}), 400

    db.session.commit()
    return jsonify({"message": "Livre modifié avec succès !"})


# ── DELETE supprimer un livre ──────────────────────────────────────────────────
@livres_bp.route("/<int:id_livre>", methods=["DELETE"])
def supprimer_livre(id_livre):
    livre = Livre.query.get(id_livre)
    if not livre:
        return jsonify({"erreur": "Livre introuvable"}), 404

    db.session.delete(livre)
    db.session.commit()
    return jsonify({"message": "Livre supprimé avec succès !"})
