import customtkinter as ctk
import requests
from tkinter import messagebox
from datetime import datetime

BASE_URL  = "http://127.0.0.1:5000"
ANNEE_MAX = datetime.now().year
ANNEE_MIN = 1000

CATEGORIES = [
    "Roman", "Science-Fiction", "Philosophie", "Histoire", "Informatique",
    "Poésie", "Théâtre", "Autobiographie", "Économie", "Politique",
    "Satire", "Nouvelle", "Correspondance", "Non classé",
]


def _erreur_champ(entry, message):
    entry.configure(border_color="#e05252")
    messagebox.showwarning("Saisie invalide", message)


def _reset(entry):
    entry.configure(border_color=("gray65", "gray30"))


def ouvrir_modifier(id_livre: int, callback_rafraichir=None):
    try:
        resp = requests.get(f"{BASE_URL}/livres/{id_livre}", timeout=5)
        if resp.status_code != 200:
            messagebox.showerror("Erreur", "Livre introuvable.")
            return
        livre = resp.json()
    except Exception as e:
        messagebox.showerror("Erreur", str(e))
        return

    win = ctk.CTkToplevel()
    win.title(f"✏️ Modifier — {livre['titre']}")
    win.geometry("520x740")
    win.resizable(False, False)
    win.grab_set()
    win.attributes("-topmost", True)

    ctk.CTkLabel(win, text="Modifier le livre",
                 font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(22, 16))

    # ── Champs pré-remplis ────────────────────────────────────────────────────
    titre_entry = ctk.CTkEntry(win, placeholder_text="Titre *", width=420)
    titre_entry.insert(0, livre.get("titre", ""))
    titre_entry.pack(pady=6, padx=50, fill="x")
    titre_entry.bind("<FocusIn>", lambda e: _reset(titre_entry))

    auteur_entry = ctk.CTkEntry(win, placeholder_text="Auteur *", width=420)
    auteur_entry.insert(0, livre.get("auteur", ""))
    auteur_entry.pack(pady=6, padx=50, fill="x")
    auteur_entry.bind("<FocusIn>", lambda e: _reset(auteur_entry))

    ctk.CTkLabel(win, text="Catégorie").pack(anchor="w", padx=52)
    cat_actuelle = livre.get("categorie", "Roman")
    if cat_actuelle not in CATEGORIES:
        CATEGORIES.append(cat_actuelle)
    categorie_var = ctk.StringVar(value=cat_actuelle)
    ctk.CTkOptionMenu(win, values=CATEGORIES, variable=categorie_var, width=420).pack(pady=6, padx=50)

    annee_entry = ctk.CTkEntry(win, placeholder_text=f"Année de publication (max {ANNEE_MAX})", width=420)
    annee_entry.insert(0, str(livre.get("annee_publication") or ""))
    annee_entry.pack(pady=6, padx=50, fill="x")
    annee_entry.bind("<FocusIn>", lambda e: _reset(annee_entry))

    quantite_entry = ctk.CTkEntry(win, placeholder_text="Exemplaires disponibles * (≥ 0)", width=420)
    quantite_entry.insert(0, str(livre.get("quantite_disponible", 1)))
    quantite_entry.pack(pady=6, padx=50, fill="x")
    quantite_entry.bind("<FocusIn>", lambda e: _reset(quantite_entry))

    ctk.CTkLabel(win, text="Statut").pack(anchor="w", padx=52)
    statut_var  = ctk.StringVar(value=livre.get("statut", "disponible"))
    radio_frame = ctk.CTkFrame(win, fg_color="transparent")
    radio_frame.pack(pady=5, padx=50, fill="x")
    for val, txt in [("disponible", "Disponible"), ("emprunté", "Emprunté"), ("réservé", "Réservé")]:
        ctk.CTkRadioButton(radio_frame, text=txt, variable=statut_var, value=val).pack(side="left", padx=12)

    date_retour_entry = ctk.CTkEntry(win,
        placeholder_text="Date de retour (JJ/MM/AAAA)", width=420)
    date_retour_entry.insert(0, livre.get("date_retour") or "")
    date_retour_entry.pack(pady=6, padx=50, fill="x")
    date_retour_entry.bind("<FocusIn>", lambda e: _reset(date_retour_entry))

    ctk.CTkLabel(win, text="ℹ️  Format : 25/06/2026",
                 font=ctk.CTkFont(size=11), text_color="gray").pack(anchor="w", padx=52)

    # ── Soumission ────────────────────────────────────────────────────────────
    def enregistrer():
        titre  = titre_entry.get().strip()
        auteur = auteur_entry.get().strip()
        if not titre:
            _erreur_champ(titre_entry, "Le titre est obligatoire.")
            return
        if not auteur:
            _erreur_champ(auteur_entry, "L'auteur est obligatoire.")
            return

        try:
            qte = int(quantite_entry.get().strip())
            if qte < 0:
                raise ValueError
        except ValueError:
            _erreur_champ(quantite_entry, "La quantité doit être un nombre entier positif (≥ 0).")
            return

        annee = None
        if annee_entry.get().strip():
            try:
                annee = int(annee_entry.get().strip())
                if annee < ANNEE_MIN or annee > ANNEE_MAX:
                    raise ValueError
            except ValueError:
                _erreur_champ(annee_entry,
                    f"L'année doit être entre {ANNEE_MIN} et {ANNEE_MAX}.\n"
                    f"(Nous sommes en {ANNEE_MAX}, une date future n'est pas valide.)")
                return

        date_retour = date_retour_entry.get().strip() or None
        if date_retour:
            try:
                dt = datetime.strptime(date_retour, "%d/%m/%Y")
                if dt.date() <= datetime.now().date():
                    raise ValueError
            except ValueError:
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
            resp = requests.put(f"{BASE_URL}/livres/{id_livre}", json=data, timeout=8)
            if resp.status_code == 200:
                messagebox.showinfo("Succès", "✅ Livre modifié avec succès !")
                if callback_rafraichir:
                    callback_rafraichir()
                win.destroy()
            else:
                messagebox.showerror("Erreur", resp.json().get("erreur", resp.text))
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Connexion", "Impossible de joindre le serveur Flask.")
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    ctk.CTkButton(win, text="💾 Enregistrer les modifications", height=42,
                  fg_color="#2fa572", hover_color="#238a5e",
                  font=ctk.CTkFont(size=14, weight="bold"),
                  command=enregistrer).pack(pady=18, padx=50, fill="x")