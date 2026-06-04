import os

# ── SQLite (recommandé, aucune installation requise) ──────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SQLITE_PATH = os.path.join(BASE_DIR, "bibliotheque.db")


def get_database_uri():
    return f"sqlite:///{SQLITE_PATH}"
