from pydantic import BaseModel

from src.game import Game
from src.wordle.utils import choose_target


def choose_random_word():
    return str.lower(choose_target())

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
    def __init__(self, HP, secret = None):
        super().__init__()
        self.HP = HP
        if secret is not None:
            self.secret = secret.lower()
        else:
            self.secret = choose_random_word()
        self.good_props = []
        self.bad_props = []

    def play_turn(self, prop):
        if self.status != "playing":
            raise ValueError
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
        

