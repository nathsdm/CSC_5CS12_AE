# Projet d'Infrastructures et systèmes logiciels

## Plateforme de mini-jeux

Notre projet dans le cadre du cours Infrastructures et systèmes logiciels
consiste en une plateforme regroupant 4 mini-jeux : Wordle, 
Hangman, Sudoku et Mastermind.

La version finale du projet a été déployée à l'adresse suivante : [Mini-jeux](https://csc-5cs12-ae.fastapicloud.dev/).


## Technologies utilisées

- Python pour les quatre jeux
- FastAPI pour le serveur web
- HTML, CSS et JavaScript pour l'interface utilisateur
- Docker pour la conteneurisation
- uv pour l'installation de l'environnement Python et la gestion des dépendances

## Lancement du projet

### Avec Docker

Pour lancer le projet, il suffit d'exécuter la commande suivante dans le terminal à la racine du projet :

```bash
docker-compose up --build
```

Ensuite depuis un navigateur, il suffit d'accéder à l'adresse suivante : [http://localhost:8000](http://localhost:8000)

### Sans Docker

L'application peut également se lancer en local
sans utiliser Docker. Toujours depuis la racine du projet, il faut dans un premier temps installer les dépendances :

```bash
uv sync
```

Puis lancer le serveur :

```bash
uv run uvicorn main:app --reload
```

L'application est accessible à la même adresse que
lors du lancement avec Docker.

## Organisation du projet

```text
.
├── src/
├── tests/
├── main.py
├── Dockerfile
├── compose.yaml
├── pyproject.toml
├── requirements.txt
└── uv.lock
```

- `src/` contient le code source de la plateforme.
- `tests/` contient les tests unitaires.
- `main.py` est le fichier pour lancer l'application.
- `Dockerfile` permet de construire l'image Docker.
- `compose.yaml` contient la configuration de Docker Compose.
- `pyproject.toml` contient la configuration du projet Python.
- `requirements.txt` liste les dépendances Python.
- `uv.lock` permet de fixer les versions des dépendances.

## Mini-jeux disponibles

A ce jour, notre plateforme propose 4 mini-jeux :

- **Mastermind** : retrouver une combinaison de chiffres. Le joueur propose une combinaison de chiffres puis l'interface renvoie le nombre de chiffres bien placés et le nombre de chiffres mal placés. 

- **Wordle** : trouver un mot de cinq lettres en six essais maximum. Après chaque tentative, un code couleur indique quelles lettres sont présentes dans le mot et si elles sont bien placées. 

- **Sudoku** : une grille de 9 × 9 cases à remplir de sorte à ce que chaque ligne, chaque colonne et chaque carré de 3 × 3 contienne une seule fois les chiffres de 1 à 9.

- **Hangman (pendu)** : retrouver un mot en proposant des lettres une par une. Chaque lettre incorrecte fait perdre une vie au joueur mais il est possible de demander un indice par partie.

## Tests unitaires

Les tests unitaires sont regroupés dans le dossier `tests/` et ont été écrits avec pytest. Ils peuvent être lancés directement depuis la racine du projet avec la commande suivante :

```bash
uv run pytest
```

Chaque jeu dispose de son propre fichier de tests :

- `test_mastermind.py` 
- `test_wordle.py` 
- `test_sudoku.py` 
- `test_hangman.py` 

## Noms des étudiants ayant participé au projet

- Vadim GISSEROT-BOUKHLEF
- Jules HAJJAR
- Axelle MORNAND
- Gabriel PEZENNEC
- Nathan SOARES DE MELO

## Usage de l'IA dans le projet

Le fichier `src/games.css` a été généré en grande partie par l'IA de Gemini, afin de compléter de façon cohérente les ressources importées depuis [templatemo.com](https://templatemo.com/).

En dehors de ce cas d'usage, GitHub Copilot in-line a été utilisé pour générer du code JavaScript et HTML. Cet outil permet de générer du code en fonction du contexte et des commentaires présents dans les fichiers. C'est donc un outil hybride qui combine l'IA et l'expertise humaine pour produire un code de qualité.

Le code Python a été écrit par le groupe sans l'assistance de l'IA.
