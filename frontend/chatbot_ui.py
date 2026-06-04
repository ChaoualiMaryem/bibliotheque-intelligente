import customtkinter as ctk
import requests
import threading

BASE_URL = "http://127.0.0.1:5000"


def ouvrir_chatbot():
    win = ctk.CTkToplevel()
    win.title("🤖 BIBLIO — Assistant IA")
    win.geometry("640x720")
    win.resizable(True, True)

    # ── En-tête ────────────────────────────────────────────────────────────────
    entete = ctk.CTkFrame(win, fg_color="#1a1a2e", corner_radius=0)
    entete.pack(fill="x")
    ctk.CTkLabel(
        entete,
        text="📚 BIBLIO — Assistant Bibliothécaire IA",
        font=ctk.CTkFont(size=16, weight="bold"),
        text_color="white",
    ).pack(pady=14)

    # ── Zone de chat ───────────────────────────────────────────────────────────
    chat_zone = ctk.CTkScrollableFrame(win)
    chat_zone.pack(fill="both", expand=True, padx=12, pady=10)

    # Message de bienvenue
    _ajouter_message(
        chat_zone,
        "🤖 Bonjour ! Je suis BIBLIO, votre assistant bibliothécaire. "
        "Posez-moi vos questions sur nos livres, leur disponibilité, ou demandez-moi une recommandation !",
        cote="gauche",
    )

    # ── Barre de saisie ────────────────────────────────────────────────────────
    bas = ctk.CTkFrame(win)
    bas.pack(fill="x", padx=12, pady=12)

    saisie = ctk.CTkEntry(
        bas,
        placeholder_text="Posez votre question ici...",
        height=42,
        font=ctk.CTkFont(size=13),
    )
    saisie.pack(side="left", fill="x", expand=True, padx=(0, 8))

    btn_envoyer = ctk.CTkButton(
        bas,
        text="Envoyer ➤",
        width=110,
        height=42,
        font=ctk.CTkFont(size=13, weight="bold"),
        command=lambda: _envoyer(saisie, chat_zone, btn_envoyer),
    )
    btn_envoyer.pack(side="right")

    saisie.bind("<Return>", lambda e: _envoyer(saisie, chat_zone, btn_envoyer))
    saisie.focus()


# ── Helpers ────────────────────────────────────────────────────────────────────

def _ajouter_message(parent, texte: str, cote: str = "gauche"):
    """Ajoute une bulle de message (gauche = bot, droite = utilisateur)."""
    couleur_bg    = "#2a2d3e" if cote == "gauche" else "#1f538d"
    ancrage       = "w"      if cote == "gauche" else "e"
    padding_left  = (8, 80)  if cote == "gauche" else (80, 8)

    bulle = ctk.CTkFrame(parent, fg_color=couleur_bg, corner_radius=12)
    bulle.pack(anchor=ancrage, padx=padding_left, pady=5, fill="x")

    ctk.CTkLabel(
        bulle,
        text=texte,
        justify="left",
        wraplength=440,
        font=ctk.CTkFont(size=12),
    ).pack(padx=14, pady=10)


def _envoyer(saisie: ctk.CTkEntry, chat_zone, btn_envoyer: ctk.CTkButton):
    message = saisie.get().strip()
    if not message:
        return

    # Affiche le message de l'utilisateur
    _ajouter_message(chat_zone, f"🧑 {message}", cote="droite")
    saisie.delete(0, "end")

    # Indicateur de chargement
    indicateur = ctk.CTkLabel(
        chat_zone,
        text="🤖 BIBLIO est en train de répondre...",
        text_color="gray",
        font=ctk.CTkFont(size=12, slant="italic"),
    )
    indicateur.pack(anchor="w", padx=(8, 80), pady=3)

    btn_envoyer.configure(state="disabled", text="...")

    # Appel API en thread (pour ne pas bloquer l'UI)
    def appel_api():
        try:
            resp = requests.post(
                f"{BASE_URL}/chatbot/",
                json={"message": message},
                timeout=40,
            )
            if resp.status_code == 200:
                reponse = resp.json().get("reponse", "Aucune réponse reçue.")
            else:
                reponse = f"❌ Erreur serveur ({resp.status_code})"
        except requests.exceptions.ConnectionError:
            reponse = "❌ Impossible de joindre le serveur Flask. Vérifiez que backend/app.py est lancé."
        except requests.exceptions.Timeout:
            reponse = "❌ Le serveur met trop de temps à répondre. Réessayez."
        except Exception as e:
            reponse = f"❌ Erreur : {str(e)}"

        # Mise à jour UI dans le thread principal
        chat_zone.after(0, lambda: _afficher_reponse(indicateur, chat_zone, reponse, btn_envoyer))

    threading.Thread(target=appel_api, daemon=True).start()


def _afficher_reponse(indicateur, chat_zone, reponse: str, btn_envoyer: ctk.CTkButton):
    indicateur.destroy()
    _ajouter_message(chat_zone, f"🤖 {reponse}", cote="gauche")
    btn_envoyer.configure(state="normal", text="Envoyer ➤")

    # Fait défiler vers le bas
    chat_zone._parent_canvas.yview_moveto(1.0)
