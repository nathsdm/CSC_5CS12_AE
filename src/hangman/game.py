from pydantic import BaseModel
import time
from src.game import Game
import random
from pathlib import Path

WORDS_DATABASE = Path(__file__).parent / "google-10000-english-no-swears.txt"

def choose_random_word():
    with open(WORDS_DATABASE, encoding="utf-8") as file:
        words = file.read().splitlines()
    list_words = [word for word in words if (len(word) >= 4)]
    return str.lower(random.choice(list_words))

def is_choice_legal(prop:str):
    if len(prop) == 1 and isinstance(prop,str) == True and prop.isalpha() == True:
        return True
    else:
        return False

def build_masked_word(secret: str, list_prop: list[str]):
    list_secret = list(secret)
    for i, l in enumerate(list_secret):
        if l not in list_prop:
            list_secret[i] = "_"
    return "".join(list_secret)


class Hangman(Game):
    def __init__(self, HP, secret = None, difficulty  = "easy"):
        super().__init__()
        self.HP = HP
        if secret is not None:
            self.secret = secret.lower()
        else:
            self.secret = choose_random_word()
        self.good_props = []
        self.bad_props = []
        self.use_clue = False
        self.time = time.monotonic()
        if difficulty =="easy":
            self.max_time = 100000
        elif difficulty == "medium":
            self.max_time = 90.0
        elif difficulty == "hard":
            self.max_time = 60.0
        else:
            raise ValueError


    def play_turn(self, prop):
        if self.status != "playing":
            raise ValueError
        if time.monotonic() - self.time > self.max_time:
            self.status = "lost"
            raise ValueError("Temps écoulé")
        if is_choice_legal(prop) == False:
            raise ValueError
        else:
            prop = str.lower(prop)
            if prop in self.good_props or prop in self.bad_props:
                return build_masked_word(self.secret, self.good_props)
            else:
                if prop in self.secret:
                    self.good_props.append(prop)
                else:
                    self.bad_props.append(prop)
                    self.HP-=1
        masked_word = build_masked_word(self.secret, self.good_props)
        if "_" not in masked_word:
            self.status = "won"
        if self.HP == 0:
            self.status = "lost"
        return masked_word  

    def guess_word(self, word):
        if self.status != "playing":
            raise ValueError
        if time.monotonic() - self.time > self.max_time:
            self.status = "lost"
            raise ValueError("Temps écoulé")
        if str.lower(word) == self.secret:
            self.status = "won"
            return self.secret
        else:
            self.HP -=1
            if self.HP == 0:
                self.status = "lost"
        return build_masked_word(self.secret, self.good_props)

    def ask_for_help(self):
        '''
        for not so intelligent people
        '''
        if self.status != "playing":
            raise ValueError
        if time.monotonic() - self.time > self.max_time:
            self.status = "lost"
            raise ValueError("Temps écoulé")
        if self.use_clue == True:
            raise ValueError
        for l in list(self.secret):
            if l not in self.good_props:
                self.good_props.append(l)
                self.use_clue = True
                break
        masked_word = build_masked_word(self.secret, self.good_props)

        if "_" not in masked_word:
            self.status = "won"
        return masked_word

    def hangman_imgs_path(self):
        nbr = 7 - self.HP
        return str(nbr) + ".png"
class HangmanConfig(BaseModel):
    HP: int = 6


class HangmanInput(BaseModel):
    prop: str

