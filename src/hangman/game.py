from pydantic import BaseModel
import time
from src.game import Game
import random
from pathlib import Path

WORDS_DATABASE = Path(__file__).parent / "google-10000-english-no-swears.txt"

def choose_random_word():
    '''
    choose a random secret word from google 10 000 most frequent words

    output :
        - word (str) : random secret word of length >= 4 in lowercase
    '''
    with open(WORDS_DATABASE, encoding="utf-8") as file:
        words = file.read().splitlines()
    list_words = [word for word in words if (len(word) >= 4)] # filter on length because else it is too easy
    return str.lower(random.choice(list_words))

def is_choice_legal(prop:str):
    '''
    helper to check if the proposed letter is indeed an alphabetic single letter
    only used if playing in the terminal

    inputs :
        - prop (str) : proposed letter
    output :
        - bool : true if valid, else false
    '''
    # isalpha checks returns True if the char is a letter from the alphabet
    if len(prop) == 1 and isinstance(prop,str) == True and prop.isalpha() == True:
        return True
    else:
        return False

def build_masked_word(secret: str, list_prop: list[str]):
    '''
    given a list of our correct letter proposals, build the remaining masked parts of the word

    inputs :
        - secret (str) : secret word
        - list_prop (list[str]) : correct letters found so far
    output :
        - str : masked word with '_' for missing letters
    '''
    list_secret = list(secret)
    # loop on the secret words letter
    # if one of the letters is not in our proposal then we have not guessed it yet
    # so we mask it by "_"
    for i, l in enumerate(list_secret):
        if l not in list_prop:
            list_secret[i] = "_"
    return "".join(list_secret) # concat the list into a word


class Hangman(Game):
    def __init__(self, HP, secret = None, difficulty  = "easy"):
        super().__init__()
        # HP = number of tries left
        self.HP = HP
        if secret is not None:
            self.secret = secret.lower()
        else:
            self.secret = choose_random_word()

        self.good_props = []
        self.bad_props = []

        # only one chance of using the clue method !
        self.use_clue = False
        # starting time in seconds
        self.time = time.monotonic()

        # 3 modes with different max time in seconds
        if difficulty =="easy":
            self.max_time = 100000
        elif difficulty == "medium":
            self.max_time = 90.0
        elif difficulty == "hard":
            self.max_time = 60.0
        else:
            raise ValueError


    def play_turn(self, prop):
        '''
        play one letter and update hp, lists and status

        inputs :
            - prop (str) : proposed letter
        output :
            - str : updated masked word
        '''
        if self.status != "playing":
            raise ValueError
        # no more time = lost
        if time.monotonic() - self.time > self.max_time:
            self.status = "lost"
            raise ValueError("Temps écoulé")
        if is_choice_legal(prop) == False:
            raise ValueError
        else:
            prop = str.lower(prop)
            # avoid duplicates
            if prop in self.good_props or prop in self.bad_props:
                return build_masked_word(self.secret, self.good_props)
            else:
                # either we guess right or we guess wrong and lose a point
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
        '''
        try to guess the whole secret word at once

        inputs :
            - word (str) : proposed word
        output :
            - str : secret word if won, else current masked word
        '''
        if self.status != "playing":
            raise ValueError
        if time.monotonic() - self.time > self.max_time:
            self.status = "lost"
            raise ValueError("Temps écoulé")
        # a full guess
        if str.lower(word) == self.secret:
            self.status = "won"
            return self.secret
        # else we lose a point too !
        else:
            self.HP -=1
            if self.HP == 0:
                self.status = "lost"
        return build_masked_word(self.secret, self.good_props)

    def ask_for_help(self):
        '''
        for not so intelligent people
        output :
            - str : masked word with one new letter revealed
        '''
        if self.status != "playing":
            raise ValueError
        if time.monotonic() - self.time > self.max_time:
            self.status = "lost"
            raise ValueError("Temps écoulé")
        if self.use_clue == True:
            raise ValueError
        # look at the letters we have not found yet and add the first one to our proposals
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
        '''
        get the hangman image filename corresponding to current hp
        output :
            - str : filename from "1.png" to "7.png"
        '''
        nbr = 7 - self.HP
        return str(nbr) + ".png"
class HangmanConfig(BaseModel):
    HP: int = 6
    difficulty: str = "easy"


class HangmanInput(BaseModel):
    prop: str

