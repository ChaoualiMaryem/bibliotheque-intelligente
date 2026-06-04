import customtkinter as ctk
import requests
from tkinter import messagebox
import ajouter
import chatbot_ui
from modifier import ouvrir_modifier
from supprimer import supprimer_livre

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BASE_URL = "http://127.0.0.1:5000"

STATUT_COULEUR = {
    "disponible": "#2fa572",
    "emprunté":   "#e05252",
    "réservé":    "#d4a017",
}
STATUT_EMOJI = {
    "disponible": "🟢",
    "emprunté":   "🔴",
    "réservé":    "🟡",
}

app = ctk.CTk()
app.title("📚 Bibliothèque Intelligente")
app.geometry("1100x750")
app.minsize(800, 600)


# ── Fonctions ──────────────────────────────────────────────────────────────────

def charger_livres(terme=""):
    try:
        if terme.strip():
            resp = requests.get(f"{BASE_URL}/livres/recherche", params={"q": terme}, timeout=5)
        else:
            resp = requests.get(f"{BASE_URL}/livres/", timeout=5)

        if resp.status_code == 200:
            afficher_liste(resp.json())
        else:
            messagebox.showerror("Erreur", f"Impossible de charger les livres ({resp.status_code})")
    except requests.exceptions.ConnectionError:
        messagebox.showerror("Connexion refusée",
                             "Impossible de joindre le serveur Flask.\nVérifiez que backend/app.py est lancé.")
    except Exception as e:
        messagebox.showerror("Erreur", str(e))


def afficher_liste(livres: list):
    """Affiche les livres en lignes (style tableau lisible)."""
    for widget in contenu.winfo_children():
        widget.destroy()

    if not livres:
        vide_frame = ctk.CTkFrame(contenu, fg_color="transparent")
        vide_frame.pack(expand=True, pady=80)
        ctk.CTkLabel(vide_frame, text="📭", font=ctk.CTkFont(size=40)).pack()
        ctk.CTkLabel(vide_frame, text="Aucun livre trouvé.",
                     font=ctk.CTkFont(size=15), text_color="gray").pack(pady=8)
        return

    # Compteur de résultats
    ctk.CTkLabel(contenu, text=f"{len(livres)} livre(s) trouvé(s)",
                 font=ctk.CTkFont(size=11), text_color="#5a7a9a").pack(anchor="w", padx=12, pady=(6, 2))

    # En-tête du tableau
    entete = ctk.CTkFrame(contenu, fg_color="#1e2a38", corner_radius=8)
    entete.pack(fill="x", padx=8, pady=(0, 2))

    # Largeurs fixes pour chaque colonne (en pixels)
    COL_WIDTHS = [50, 280, 200, 150, 130, 95]
    entetes_txt = ["ID", "Titre", "Auteur", "Catégorie", "Statut", ""]

    for col, (txt, w) in enumerate(zip(entetes_txt, COL_WIDTHS)):
        ctk.CTkLabel(entete, text=txt, font=ctk.CTkFont(size=12, weight="bold"),
                     text_color="#aac4e0", width=w, anchor="w"
                     ).grid(row=0, column=col, padx=(10 if col == 0 else 6), pady=8, sticky="w")

    # Lignes
    for i, livre in enumerate(livres):
        statut  = (livre.get("statut") or "disponible").lower()
        couleur = STATUT_COULEUR.get(statut, "#888")
        emoji   = STATUT_EMOJI.get(statut, "⚪")
        bg      = "#18222f" if i % 2 == 0 else "#1c2840"

        ligne = ctk.CTkFrame(contenu, fg_color=bg, corner_radius=6)
        ligne.pack(fill="x", padx=8, pady=1)

        # ID
        ctk.CTkLabel(ligne, text=str(livre["id_livre"]),
                     font=ctk.CTkFont(size=12), text_color="#7a9ec0",
                     width=COL_WIDTHS[0], anchor="w"
                     ).grid(row=0, column=0, padx=10, pady=10, sticky="w")

        # Titre (tronqué si trop long)
        titre = livre["titre"]
        if len(titre) > 38:
            titre = titre[:35] + "…"
        ctk.CTkLabel(ligne, text=titre, font=ctk.CTkFont(size=13, weight="bold"),
                     width=COL_WIDTHS[1], anchor="w"
                     ).grid(row=0, column=1, padx=6, pady=10, sticky="w")

        # Auteur
        auteur = livre["auteur"]
        if len(auteur) > 26:
            auteur = auteur[:23] + "…"
        ctk.CTkLabel(ligne, text=auteur, font=ctk.CTkFont(size=12),
                     text_color="#b0b8c8", width=COL_WIDTHS[2], anchor="w"
                     ).grid(row=0, column=2, padx=6, pady=10, sticky="w")

        # Catégorie
        cat = livre.get("categorie", "-")
        if len(cat) > 18:
            cat = cat[:15] + "…"
        ctk.CTkLabel(ligne, text=cat,
                     font=ctk.CTkFont(size=12), text_color="#8fa8c8",
                     width=COL_WIDTHS[3], anchor="w"
                     ).grid(row=0, column=3, padx=6, pady=10, sticky="w")

        # Statut badge coloré — couleur d'arrière-plan assombrie sans alpha
        BADGE_BG = {"#2fa572": "#1a4a35", "#e05252": "#4a1f1f", "#d4a017": "#4a3a0a"}
        badge_bg = BADGE_BG.get(couleur, "#2a3545")
        badge = ctk.CTkFrame(ligne, fg_color=badge_bg, corner_radius=10)
        badge.grid(row=0, column=4, padx=6, pady=6, sticky="w")
        ctk.CTkLabel(badge, text=f"{emoji} {statut.capitalize()}",
                     text_color=couleur, font=ctk.CTkFont(size=11, weight="bold")
                     ).pack(padx=10, pady=4)

        # Bouton Détails
        ctk.CTkButton(
            ligne, text="Détails →", width=COL_WIDTHS[5], height=30,
            fg_color="#2a3f5a", hover_color="#3a5070",
            font=ctk.CTkFont(size=11),
            command=lambda lid=livre["id_livre"]: afficher_details(lid),
        ).grid(row=0, column=5, padx=(6, 10), pady=6, sticky="e")


def afficher_details(id_livre: int):
    try:
        resp = requests.get(f"{BASE_URL}/livres/{id_livre}", timeout=5)
        if resp.status_code != 200:
            messagebox.showerror("Erreur", "Livre introuvable")
            return
        livre = resp.json()
    except Exception as e:
        messagebox.showerror("Erreur", str(e))
        return

    statut  = (livre.get("statut") or "").lower()
    couleur = STATUT_COULEUR.get(statut, "#888")
    emoji   = STATUT_EMOJI.get(statut, "⚪")
    BADGE_BG = {"#2fa572": "#1a4a35", "#e05252": "#4a1f1f", "#d4a017": "#4a3a0a"}

    win = ctk.CTkToplevel(app)
    win.title("Détails du livre")
    win.geometry("580x560")
    win.resizable(False, False)
    win.attributes("-topmost", True)
    win.grab_set()

    # ── En-tête avec titre + badge statut
    header = ctk.CTkFrame(win, fg_color="#141d2b", corner_radius=0, height=90)
    header.pack(fill="x")
    header.pack_propagate(False)

    titre_txt = livre['titre']
    if len(titre_txt) > 42:
        titre_txt = titre_txt[:39] + "…"
    ctk.CTkLabel(header, text=f"📖  {titre_txt}",
                 font=ctk.CTkFont(size=18, weight="bold"),
                 text_color="white").place(relx=0.5, rely=0.38, anchor="center")

    badge_bg = BADGE_BG.get(couleur, "#2a3545")
    badge = ctk.CTkFrame(header, fg_color=badge_bg, corner_radius=10)
    badge.place(relx=0.5, rely=0.75, anchor="center")
    ctk.CTkLabel(badge, text=f"{emoji}  {statut.capitalize()}",
                 text_color=couleur,
                 font=ctk.CTkFont(size=12, weight="bold")).pack(padx=16, pady=4)

    # ── Séparateur coloré selon statut
    sep = ctk.CTkFrame(win, fg_color=couleur, height=3, corner_radius=0)
    sep.pack(fill="x")

    # ── Corps
    corps = ctk.CTkScrollableFrame(win, fg_color="transparent")
    corps.pack(fill="both", expand=True, padx=24, pady=16)

    ICONES = {
        "ID": "🆔", "Auteur": "✍️", "Catégorie": "🏷️",
        "Année": "📅", "Exemplaires": "📦", "Statut": emoji, "Retour prévu": "🔄",
    }
    champs = [
        ("ID",           str(livre["id_livre"])),
        ("Auteur",       livre["auteur"]),
        ("Catégorie",    livre.get("categorie", "-")),
        ("Année",        str(livre.get("annee_publication") or "Inconnue")),
        ("Exemplaires",  str(livre["quantite_disponible"])),
        ("Statut",       livre["statut"].capitalize()),
    ]
    if livre.get("date_retour"):
        champs.append(("Retour prévu", livre["date_retour"]))

    for label, valeur in champs:
        icone = ICONES.get(label, "•")
        row = ctk.CTkFrame(corps, fg_color="#1a2535", corner_radius=8)
        row.pack(fill="x", pady=4)
        row.grid_columnconfigure(1, weight=1)

        # Icône + label
        ctk.CTkLabel(row, text=f"{icone}  {label}",
                     font=ctk.CTkFont(size=12), text_color="#7a9ec0",
                     width=130, anchor="w"
                     ).grid(row=0, column=0, padx=14, pady=10, sticky="w")

        # Séparateur vertical
        ctk.CTkFrame(row, fg_color="#2a3a50", width=1, height=24, corner_radius=0
                     ).grid(row=0, column=0, padx=(144, 0), pady=10, sticky="w")

        # Valeur
        val_color = couleur if label == "Statut" else "white"
        val_weight = "bold" if label in ("Auteur", "Statut") else "normal"
        ctk.CTkLabel(row, text=valeur,
                     font=ctk.CTkFont(size=13, weight=val_weight),
                     text_color=val_color, anchor="w"
                     ).grid(row=0, column=1, padx=14, pady=10, sticky="w")

    # ── Boutons
    btn_frame = ctk.CTkFrame(win, fg_color="#141d2b", corner_radius=0, height=72)
    btn_frame.pack(fill="x", side="bottom")
    btn_frame.pack_propagate(False)

    ctk.CTkButton(btn_frame, text="✏️  Modifier", width=200, height=44,
                  fg_color="#2fa572", hover_color="#238a5e",
                  font=ctk.CTkFont(size=14, weight="bold"),
                  corner_radius=10,
                  command=lambda: [win.destroy(), ouvrir_modifier(id_livre, charger_livres)],
                  ).place(relx=0.27, rely=0.5, anchor="center")

    ctk.CTkButton(btn_frame, text="🗑️  Supprimer", width=200, height=44,
                  fg_color="#c0392b", hover_color="#962d22",
                  font=ctk.CTkFont(size=14, weight="bold"),
                  corner_radius=10,
                  command=lambda: supprimer_livre(id_livre, win, charger_livres),
                  ).place(relx=0.73, rely=0.5, anchor="center")


# ── Barre du haut ──────────────────────────────────────────────────────────────
top = ctk.CTkFrame(app, fg_color="#141d2b", corner_radius=0)
top.pack(fill="x")

inner_top = ctk.CTkFrame(top, fg_color="transparent")
inner_top.pack(fill="x", padx=20, pady=12)

ctk.CTkLabel(inner_top, text="📚 Bibliothèque Intelligente",
             font=ctk.CTkFont(size=20, weight="bold")).pack(side="left", padx=5)

recherche_entry = ctk.CTkEntry(inner_top,
    placeholder_text="🔍  Titre, auteur, catégorie ou ID...",
    width=340, height=36)
recherche_entry.pack(side="left", padx=18)

ctk.CTkButton(inner_top, text="Rechercher", width=110, height=36,
              command=lambda: charger_livres(recherche_entry.get())).pack(side="left", padx=4)

ctk.CTkButton(inner_top, text="⟳ Réinitialiser", width=130, height=36,
              fg_color="#2a3545", hover_color="#3a4a60",
              command=lambda: [recherche_entry.delete(0, "end"), charger_livres()]).pack(side="left", padx=4)

# ── Contenu principal (liste) ──────────────────────────────────────────────────
contenu = ctk.CTkScrollableFrame(app)
contenu.pack(fill="both", expand=True, padx=12, pady=8)

# ── Barre du bas ───────────────────────────────────────────────────────────────
bas = ctk.CTkFrame(app, fg_color="#141d2b", corner_radius=0, height=62)
bas.pack(fill="x", side="bottom")
bas.pack_propagate(False)

ctk.CTkLabel(bas, text="💡 Des questions ? Parlez à BIBLIO, notre assistant IA !",
             font=ctk.CTkFont(size=12), text_color="#7a9ec0").pack(side="left", padx=20)

ctk.CTkButton(bas, text="🤖 Chatbot BIBLIO", height=38, width=160,
              font=ctk.CTkFont(size=13, weight="bold"),
              command=chatbot_ui.ouvrir_chatbot).pack(side="right", padx=10, pady=12)

ctk.CTkButton(bas, text="➕ Ajouter un livre", height=38, width=160,
              fg_color="#2fa572", hover_color="#238a5e",
              font=ctk.CTkFont(size=13, weight="bold"),
              command=lambda: ajouter.ouvrir_ajouter(charger_livres)).pack(side="right", padx=6, pady=12)

# ── Lancement ──────────────────────────────────────────────────────────────────
app.after(200, charger_livres)
recherche_entry.bind("<Return>", lambda e: charger_livres(recherche_entry.get()))
app.mainloop()