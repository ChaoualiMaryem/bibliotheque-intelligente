from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Livre(db.Model):
    __tablename__ = "livres"

    id_livre            = db.Column(db.Integer, primary_key=True, autoincrement=True)
    titre               = db.Column(db.String(200), nullable=False)
    auteur              = db.Column(db.String(100), nullable=False)
    categorie           = db.Column(db.String(100), nullable=False)
    annee_publication   = db.Column(db.Integer, nullable=True)
    quantite_disponible = db.Column(db.Integer, default=1)
    statut              = db.Column(db.String(50), default="disponible")   # disponible / emprunté / réservé
    date_retour         = db.Column(db.String(20), nullable=True)          # format JJ/MM/AAAA

    def to_dict(self):
        return {
            "id_livre":            self.id_livre,
            "titre":               self.titre,
            "auteur":              self.auteur,
            "categorie":           self.categorie,
            "annee_publication":   self.annee_publication,
            "quantite_disponible": self.quantite_disponible,
            "statut":              self.statut,
            "date_retour":         self.date_retour,
        }
