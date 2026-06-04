from datetime import datetime, timedelta


def _retour(jours: int) -> str:
    """Retourne une date de retour formatée JJ/MM/AAAA."""
    return (datetime.now() + timedelta(days=jours)).strftime("%d/%m/%Y")


LIVRES_DEMO = [
    # Victor Hugo
    ("Les Misérables",                    "Victor Hugo",          "Roman",          1862, 1, "emprunté",    _retour(14)),
    ("Notre-Dame de Paris",               "Victor Hugo",          "Roman",          1831, 2, "disponible",  None),
    ("Les Contemplations",                "Victor Hugo",          "Poésie",         1856, 1, "disponible",  None),
    ("Le Dernier Jour d'un Condamné",     "Victor Hugo",          "Roman",          1829, 2, "disponible",  None),
    ("Les Travailleurs de la mer",        "Victor Hugo",          "Roman",          1866, 1, "disponible",  None),

    # Albert Camus
    ("L'Étranger",                        "Albert Camus",         "Roman",          1942, 3, "disponible",  None),
    ("La Peste",                          "Albert Camus",         "Roman",          1947, 2, "disponible",  None),
    ("Le Mythe de Sisyphe",               "Albert Camus",         "Philosophie",    1942, 2, "disponible",  None),
    ("La Chute",                          "Albert Camus",         "Roman",          1956, 1, "disponible",  None),
    ("Caligula",                          "Albert Camus",         "Théâtre",        1944, 1, "emprunté",    _retour(5)),

    # George Orwell
    ("1984",                              "George Orwell",        "Science-Fiction",1949, 4, "disponible",  None),
    ("La Ferme des animaux",              "George Orwell",        "Satire",         1945, 3, "disponible",  None),
    ("Hommage à la Catalogne",            "George Orwell",        "Autobiographie", 1938, 1, "disponible",  None),
    ("Dans la dèche à Paris et à Londres","George Orwell",        "Autobiographie", 1933, 1, "réservé",     None),

    # Franz Kafka
    ("La Métamorphose",                   "Franz Kafka",          "Nouvelle",       1915, 3, "disponible",  None),
    ("Le Procès",                         "Franz Kafka",          "Roman",          1925, 2, "emprunté",    _retour(7)),
    ("Le Château",                        "Franz Kafka",          "Roman",          1926, 1, "disponible",  None),
    ("Lettre au père",                    "Franz Kafka",          "Correspondance", 1919, 1, "disponible",  None),

    # Fiodor Dostoïevski
    ("Crime et Châtiment",                "Fiodor Dostoïevski",   "Roman",          1866, 3, "disponible",  None),
    ("Les Frères Karamazov",              "Fiodor Dostoïevski",   "Roman",          1880, 2, "disponible",  None),
    ("L'Idiot",                           "Fiodor Dostoïevski",   "Roman",          1869, 2, "emprunté",    _retour(12)),
    ("Les Démons",                        "Fiodor Dostoïevski",   "Roman",          1872, 1, "disponible",  None),
    ("Le Joueur",                         "Fiodor Dostoïevski",   "Roman",          1866, 1, "réservé",     None),

    # Jean-Paul Sartre
    ("La Nausée",                         "Jean-Paul Sartre",     "Roman",          1938, 2, "disponible",  None),
    ("L'Être et le Néant",               "Jean-Paul Sartre",     "Philosophie",    1943, 1, "emprunté",    _retour(13)),
    ("Huis clos",                         "Jean-Paul Sartre",     "Théâtre",        1944, 2, "disponible",  None),
    ("Les Mots",                          "Jean-Paul Sartre",     "Autobiographie", 1964, 1, "disponible",  None),
    ("L'Existentialisme est un humanisme","Jean-Paul Sartre",     "Philosophie",    1946, 3, "disponible",  None),

    # Simone de Beauvoir
    ("Le Deuxième Sexe T.1",              "Simone de Beauvoir",   "Philosophie",    1949, 2, "disponible",  None),
    ("Le Deuxième Sexe T.2",              "Simone de Beauvoir",   "Philosophie",    1949, 2, "disponible",  None),
    ("Mémoires d'une jeune fille rangée", "Simone de Beauvoir",   "Autobiographie", 1958, 1, "emprunté",    _retour(4)),
    ("Les Mandarins",                     "Simone de Beauvoir",   "Roman",          1954, 1, "disponible",  None),
    ("La Femme rompue",                   "Simone de Beauvoir",   "Roman",          1967, 2, "disponible",  None),

    # Friedrich Nietzsche
    ("Ainsi parlait Zarathoustra",        "Friedrich Nietzsche",  "Philosophie",    1883, 2, "disponible",  None),
    ("Par-delà bien et mal",              "Friedrich Nietzsche",  "Philosophie",    1886, 2, "disponible",  None),
    ("La Généalogie de la morale",        "Friedrich Nietzsche",  "Philosophie",    1887, 1, "emprunté",    _retour(11)),
    ("Le Gai Savoir",                     "Friedrich Nietzsche",  "Philosophie",    1882, 1, "disponible",  None),
    ("Ecce Homo",                         "Friedrich Nietzsche",  "Autobiographie", 1908, 1, "disponible",  None),

    # Karl Marx
    ("Le Capital - Livre I",              "Karl Marx",            "Économie",       1867, 2, "disponible",  None),
    ("Manifeste du Parti communiste",     "Karl Marx",            "Politique",      1848, 3, "disponible",  None),
    ("L'Idéologie allemande",             "Karl Marx",            "Philosophie",    1846, 1, "emprunté",    _retour(8)),

    # Sylvia Plath
    ("La Cloche de détresse",             "Sylvia Plath",         "Roman",          1963, 2, "disponible",  None),
    ("Ariel",                             "Sylvia Plath",         "Poésie",         1965, 1, "disponible",  None),
    ("Journaux",                          "Sylvia Plath",         "Autobiographie", 1982, 1, "emprunté",    _retour(10)),

    # Osamu Dazai
    ("La Déchéance d'un homme",           "Osamu Dazai",          "Roman",          1948, 2, "disponible",  None),
    ("Soleil couchant",                   "Osamu Dazai",          "Roman",          1947, 1, "emprunté",    _retour(6)),
    ("Cent vues du Mont Fuji",            "Osamu Dazai",          "Nouvelle",       1939, 1, "disponible",  None),
]


def seeder(db, Livre):
    """Insère les données de démo si la table est vide."""
    if Livre.query.count() == 0:
        for (titre, auteur, categorie, annee, qte, statut, date_retour) in LIVRES_DEMO:
            livre = Livre(
                titre=titre,
                auteur=auteur,
                categorie=categorie,
                annee_publication=annee,
                quantite_disponible=qte,
                statut=statut,
                date_retour=date_retour,
            )
            db.session.add(livre)
        db.session.commit()
        print(f"✅ {len(LIVRES_DEMO)} livres de démo insérés.")
