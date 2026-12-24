import uuid
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

# Import des jeux
from src.game import Game
from src.mastermind.game import Mastermind, MastermindConfig, MastermindInput
from src.wordle.game import Wordle, WordleConfig, WordleInput
from src.sudoku.sudoku import Sudoku, SudokuConfig, SudokuInput
from src.hangman.game import Hangman, HangmanConfig, HangmanInput, build_masked_word

app = FastAPI()
app.mount("/static", StaticFiles(directory="./src"), name="static")

# ========================================== #
#                  ROUTES                    #
# ========================================== #

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    with open("./src/index.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content, status_code=200)

@app.get("/mastermind", response_class=HTMLResponse)
async def read_mastermind(request: Request):
    with open("./src/mastermind/game.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content, status_code=200)

@app.get("/wordle", response_class=HTMLResponse)
async def read_wordle(request: Request):
    with open("./src/wordle/game.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content, status_code=200)

@app.get("/sudoku", response_class=HTMLResponse)
async def read_sudoku(request: Request):
    with open("./src/sudoku/game.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content, status_code=200)

@app.get("/hangman", response_class=HTMLResponse)
async def read_hangman(request: Request):
    with open("./src/hangman/game.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content, status_code=200)

# Base de données temporaire pour stocker les parties en cours sur les différents jeux
games_db: dict[str, Game] = {}

# Getter pour les jeux
def _get_game(game_id: str) -> Game:
    if game_id not in games_db:
        raise HTTPException(status_code=404, detail="Partie introuvable")
    game = games_db[game_id]
    if not isinstance(game, Game):
        raise HTTPException(status_code=400, detail="Ceci n'est pas un jeu")
    return game

# ========================================== #
#                 MASTERMIND                 #
# ========================================== #

@app.post("/api/mastermind/create")
def create_game(config: MastermindConfig):
    game_id = str(uuid.uuid4())
    games_db[game_id] = Mastermind(config.n_colors, config.code_length, config.max_attempts)
    return {"game_id": game_id, "message": "Partie Mastermind créée"}

@app.post("/api/mastermind/{game_id}/guess")
def make_guess(game_id: str, guess_input: MastermindInput):
    
    game = _get_game(game_id)
    
    try:
        exact, misplaced = game.submit_guess(tuple(guess_input.guess))
        attempts_left = game.attempts_left
        status = game.status
        return {
            "exact_matches": exact,
            "misplaced_matches": misplaced,
            "attempts_left": attempts_left,
            "status": status
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
# ========================================== #
#                  WORDLE                    #
# ========================================== #

def _wordle_response(game: Wordle, guess):
    return {
        "wordle_result": game.assess_guess(guess),
        "attempts": game.attempts,
        "status": game.status
    }

@app.post("/api/wordle/create")
def create_wordle_game(config: WordleConfig):
    game_id = str(uuid.uuid4())
    games_db[game_id] = Wordle(config.target, config.mode)
    return {"game_id": game_id, "message": "Partie Wordle créée"}

@app.post("/api/wordle/{game_id}/guess")
def make_wordle_guess(game_id: str, guess_input: WordleInput):
    
    game = _get_game(game_id)

    guess = guess_input.guess.lower()

    if not game.is_admissible(guess):
        raise ValueError("Le mot proposé n'est pas valide.")

    game.update_constraints(guess)
    game.attempts += 1
    
    # Update game status based on the guess
    if guess_input.guess == game.target:
        game.status = "won"
    elif game.attempts >= game.max_attempts:
        game.status = "lost"
    
    return _wordle_response(game, guess)

# ========================================== #
#                  SUDOKU                    #
# ========================================== #

def _sudoku_response(game:Sudoku, sudoku_input: SudokuInput):
    board = sudoku_input.board
    return {
        "solved": game.checkPlayerSolution(board),
        "errors": game.findErrors(board),
        "status": game.status
    }

@app.post("/api/sudoku/create")
def create_sudoku_game(config: SudokuConfig):
    game_id = str(uuid.uuid4())
    games_db[game_id] = Sudoku(config.difficulty)
    return {"game_id": game_id, "grid": games_db[game_id].sudoku, "message": "Partie Sudoku créée"}

@app.post("/api/sudoku/{game_id}/check")
def check_sudoku_solution(game_id: str, sudoku_input: SudokuInput):
    
    game = _get_game(game_id)

    return _sudoku_response(game, sudoku_input)
    
# ========================================== #
#                 HANGMAN                    #
# ========================================== #

def _hangman_response(game: Hangman, masked_word: str) -> dict:
    return {
        "masked_word": masked_word,
        "HP": game.HP,
        "status": game.status,
        "good_props": game.good_props,
        "bad_props": game.bad_props,
        "secret": game.secret if game.status == "lost" else None,
    }

@app.post("/api/hangman/create")
def create_hangman_game(config: HangmanConfig):

    game_id = str(uuid.uuid4())
    games_db[game_id] = Hangman(HP=config.HP, difficulty=config.difficulty)
    masked_word = build_masked_word(games_db[game_id].secret, games_db[game_id].good_props)

    return {
        "game_id": game_id,
        "masked_word": masked_word,
        "HP": games_db[game_id].HP,
        "status": games_db[game_id].status,
        "message": "Partie Hangman créée",
    }

@app.post("/api/hangman/{game_id}/guess")
def make_hangman_guess(game_id: str, guess_input: HangmanInput):
    game = _get_game(game_id)
    try:
        masked_word = game.play_turn(guess_input.prop)
        return _hangman_response(game, masked_word)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e) or "Lettre invalide ou partie terminée")

@app.post("/api/hangman/{game_id}/guess-word")
def make_hangman_word_guess(game_id: str, guess_input: HangmanInput):
    game = _get_game(game_id)
    try:
        masked_word = game.guess_word(guess_input.prop)
        return _hangman_response(game, masked_word)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e) or "Impossible de proposer un mot")

@app.post("/api/hangman/{game_id}/help")
def ask_hangman_help(game_id: str):
    game = _get_game(game_id)
    try:
        masked_word = game.ask_for_help()
        return _hangman_response(game, masked_word)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e) or "Indice déjà utilisé ou partie terminée")