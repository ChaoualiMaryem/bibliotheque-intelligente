from flask import Flask
from models.livre import db
from routes.livres_routes import livres_bp
from routes.chatbot_routes import chatbot_bp
from database import get_database_uri
from seeder import seeder
from models.livre import Livre

app = Flask(__name__)

# ── Configuration ──────────────────────────────────────────────────────────────
app.config["SQLALCHEMY_DATABASE_URI"]        = get_database_uri()
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# ── Initialisation DB ──────────────────────────────────────────────────────────
db.init_app(app)

with app.app_context():
    db.create_all()
    seeder(db, Livre)          # insère les données de démo si la table est vide

# ── Blueprints ─────────────────────────────────────────────────────────────────
app.register_blueprint(livres_bp,  url_prefix="/livres")
app.register_blueprint(chatbot_bp, url_prefix="/chatbot")

if __name__ == "__main__":
    print("🚀 Serveur Flask démarré sur http://127.0.0.1:5000")
    app.run(debug=True)
