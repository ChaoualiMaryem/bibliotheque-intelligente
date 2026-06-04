import requests
from tkinter import messagebox

BASE_URL = "http://127.0.0.1:5000"


def supprimer_livre(id_livre: int, fenetre_parent, callback_rafraichir=None):
    confirme = messagebox.askyesno(
        "Confirmer la suppression",
        f"Voulez-vous vraiment supprimer le livre ID {id_livre} ?\nCette action est irréversible."
    )
    if not confirme:
        return

    try:
        resp = requests.delete(f"{BASE_URL}/livres/{id_livre}", timeout=8)
        if resp.status_code == 200:
            messagebox.showinfo("Succès", "✅ Livre supprimé avec succès !")
            fenetre_parent.destroy()
            if callback_rafraichir:
                callback_rafraichir()
        else:
            messagebox.showerror("Erreur", resp.json().get("erreur", resp.text))
    except requests.exceptions.ConnectionError:
        messagebox.showerror("Connexion", "Impossible de joindre le serveur Flask.")
    except Exception as e:
        messagebox.showerror("Erreur", str(e))
