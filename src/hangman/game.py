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
