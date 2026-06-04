import customtkinter as ctk
import requests
from tkinter import messagebox
from datetime import datetime

BASE_URL = "http://127.0.0.1:5000"
ANNEE_MAX = datetime.now().year          # 2026
ANNEE_MIN = 1000

CATEGORIES = [
    "Roman", "Science-Fiction", "Philosophie", "Histoire", "Informatique",
    "Poésie", "Théâtre", "Autobiographie", "Économie", "Politique",
    "Satire", "Nouvelle", "Correspondance", "Non classé",
]


def _erreur_champ(entry: ctk.CTkEntry, message: str):
    """Affiche un message d'erreur et met le champ en rouge."""
    entry.configure(border_color="#e05252")
    messagebox.showwarning("Saisie invalide", message)


def _reset_couleur(entry: ctk.CTkEntry):
    entry.configure(border_color=("gray65", "gray30"))


def ouvrir_ajouter(callback_rafraichir=None):
    win = ctk.CTkToplevel()
    win.title("➕ Ajouter un livre")
    win.geometry("520x740")
    win.resizable(False, False)
    win.grab_set()

    ctk.CTkLabel(win, text="Ajouter un nouveau livre",
                 font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(22, 16))

    # ── Champs ────────────────────────────────────────────────────────────────
    titre_entry = ctk.CTkEntry(win, placeholder_text="Titre *", width=420)
    titre_entry.pack(pady=6, padx=50, fill="x")
    titre_entry.bind("<FocusIn>", lambda e: _reset_couleur(titre_entry))

    auteur_entry = ctk.CTkEntry(win, placeholder_text="Auteur *", width=420)
    auteur_entry.pack(pady=6, padx=50, fill="x")
    auteur_entry.bind("<FocusIn>", lambda e: _reset_couleur(auteur_entry))

    ctk.CTkLabel(win, text="Catégorie").pack(anchor="w", padx=52)
    categorie_var = ctk.StringVar(value="Roman")
    ctk.CTkOptionMenu(win, values=CATEGORIES, variable=categorie_var, width=420).pack(pady=6, padx=50)

    annee_entry = ctk.CTkEntry(win, placeholder_text=f"Année de publication (max {ANNEE_MAX})", width=420)
    annee_entry.pack(pady=6, padx=50, fill="x")
    annee_entry.bind("<FocusIn>", lambda e: _reset_couleur(annee_entry))

    quantite_entry = ctk.CTkEntry(win, placeholder_text="Exemplaires disponibles * (≥ 0)", width=420)
    quantite_entry.pack(pady=6, padx=50, fill="x")
    quantite_entry.bind("<FocusIn>", lambda e: _reset_couleur(quantite_entry))

    ctk.CTkLabel(win, text="Statut").pack(anchor="w", padx=52)
    statut_var  = ctk.StringVar(value="disponible")
    radio_frame = ctk.CTkFrame(win, fg_color="transparent")
    radio_frame.pack(pady=5, padx=50, fill="x")
    for val, txt in [("disponible", "Disponible"), ("emprunté", "Emprunté"), ("réservé", "Réservé")]:
        ctk.CTkRadioButton(radio_frame, text=txt, variable=statut_var, value=val).pack(side="left", padx=12)

    date_retour_entry = ctk.CTkEntry(win,
        placeholder_text="Date de retour (JJ/MM/AAAA) — si emprunté/réservé", width=420)
    date_retour_entry.pack(pady=6, padx=50, fill="x")
    date_retour_entry.bind("<FocusIn>", lambda e: _reset_couleur(date_retour_entry))

    # Hint sous le champ date
    ctk.CTkLabel(win, text="ℹ️  Format : 25/06/2026",
                 font=ctk.CTkFont(size=11), text_color="gray").pack(anchor="w", padx=52)

    msg_label = ctk.CTkLabel(win, text="", font=ctk.CTkFont(size=12))
    msg_label.pack(pady=6)

    # ── Validation & soumission ───────────────────────────────────────────────
    def soumettre():
        titre  = titre_entry.get().strip()
        auteur = auteur_entry.get().strip()

        if not titre:
            _erreur_champ(titre_entry, "Le titre est obligatoire.")
            return
        if not auteur:
            _erreur_champ(auteur_entry, "L'auteur est obligatoire.")
            return

        # Quantité : entier ≥ 0
        try:
            qte = int(quantite_entry.get().strip())
            if qte < 0:
                raise ValueError
        except ValueError:
            _erreur_champ(quantite_entry, "La quantité doit être un nombre entier positif (≥ 0).")
            return

        # Année : entier entre ANNEE_MIN et ANNEE_MAX
        annee = None
        if annee_entry.get().strip():
            try:
                annee = int(annee_entry.get().strip())
                if annee < ANNEE_MIN or annee > ANNEE_MAX:
                    raise ValueError
            except ValueError:
                _erreur_champ(annee_entry,
                    f"L'année doit être un nombre entre {ANNEE_MIN} et {ANNEE_MAX}.\n"
                    f"(Nous sommes en {ANNEE_MAX}, une date future n'est pas valide.)")
                return

        # Date de retour : format JJ/MM/AAAA et dans le futur
        date_retour = date_retour_entry.get().strip() or None
        if date_retour:
            try:
                dt = datetime.strptime(date_retour, "%d/%m/%Y")
                if dt.date() <= datetime.now().date():
                    raise ValueError("passé")
            except ValueError as ve:
                _erreur_champ(date_retour_entry,
                    "La date de retour doit être au format JJ/MM/AAAA\n"
                    "et doit être une date future.")
                return

        data = {
            "titre":               titre,
            "auteur":              auteur,
            "categorie":           categorie_var.get(),
            "annee_publication":   annee,
            "quantite_disponible": qte,
            "statut":              statut_var.get(),
            "date_retour":         date_retour,
        }
        try:
            resp = requests.post(f"{BASE_URL}/livres/", json=data, timeout=8)
            if resp.status_code == 201:
                messagebox.showinfo("Succès", "✅ Livre ajouté avec succès !")
                if callback_rafraichir:
                    callback_rafraichir()
                win.destroy()
            else:
                messagebox.showerror("Erreur", resp.json().get("erreur", resp.text))
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Connexion", "Impossible de joindre le serveur Flask.")
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def vider():
        for entry in (titre_entry, auteur_entry, annee_entry, quantite_entry, date_retour_entry):
            entry.delete(0, "end")
            _reset_couleur(entry)
        categorie_var.set("Roman")
        statut_var.set("disponible")
        msg_label.configure(text="")

    # ── Boutons ───────────────────────────────────────────────────────────────
    btn_frame = ctk.CTkFrame(win, fg_color="transparent")
    btn_frame.pack(pady=14, padx=50, fill="x")

    ctk.CTkButton(btn_frame, text="✅ Ajouter", height=42,
                  font=ctk.CTkFont(size=14, weight="bold"),
                  command=soumettre).pack(side="left", expand=True, fill="x", padx=(0, 8))

    ctk.CTkButton(btn_frame, text="🗑️ Vider", height=42,
                  fg_color="#555", hover_color="#666",
                  command=vider).pack(side="right", expand=True, fill="x", padx=(8, 0))