import pytest
import time
from src.hangman.game import Hangman, build_masked_word, choose_random_word, is_choice_legal

def test_choose_random_word():
    word = choose_random_word()
    assert isinstance(word, str)
    assert len(word) > 0
    assert word == word.lower()


def test_is_choice_legal():
    assert is_choice_legal("a")
    assert is_choice_legal("Z")
    assert not is_choice_legal("")
    assert not is_choice_legal("ab")
    assert not is_choice_legal("3")
    assert not is_choice_legal("!")


def test_build_masked_word():
    assert build_masked_word("pomme", []) == "_____"
    assert build_masked_word("pomme", ["p", "m"]) == "p_mm_"
    assert build_masked_word("pomme", ["p", "o", "m", "e"]) == "pomme"


def test_hangman_init():
    game = Hangman(6, "pomme")
    assert game.HP == 6
    assert game.secret == "pomme"
    assert game.good_props == []
    assert game.bad_props == []
    assert game.status == "playing"


def test_hangman_duplicate_letter():
    game = Hangman(3, "pomme")
    game.play_turn("z")
    assert game.HP == 2

    res = game.play_turn("z")
    assert res == "_____"
    assert game.HP == 2
    assert game.bad_props == ["z"]


def test_hangman_invalid_guess():
    game = Hangman(3, "pomme")
    with pytest.raises(ValueError):
        game.play_turn("ab")
    assert game.HP == 3


def test_hangman_win():
    game = Hangman(3, "pomme")
    game.play_turn("p")
    game.play_turn("o")
    game.play_turn("m")
    res = game.play_turn("e")

    assert res == "pomme"
    assert game.HP == 3
    assert game.status == "won"

    with pytest.raises(ValueError):
        game.play_turn("a")


def test_hangman_loss():
    game = Hangman(2, "pomme")
    game.play_turn("z")
    assert game.status == "playing"
    assert game.HP == 1

    game.play_turn("x")
    assert game.status == "lost"
    assert game.HP == 0
    assert game.bad_props == ["z", "x"]

    with pytest.raises(ValueError):
        game.play_turn("p")

def test_guess_word_wrong():
    game = Hangman(6, "pomme")
    res = game.guess_word("poire")

    assert res == "_____"
    assert game.HP == 5
    assert game.status == "playing"


def test_guess_word_win():
    game = Hangman(6, "pomme")
    res = game.guess_word("POMME")

    assert res.lower() == "pomme"
    assert game.status == "won"

    with pytest.raises(ValueError):
        game.guess_word("pomme")


def test_guess_word_loss():
    game = Hangman(1, "pomme")
    game.guess_word("poire")

    assert game.HP == 0
    assert game.status == "lost"


def test_ask_for_help():
    game = Hangman(6, "pomme")
    res = game.ask_for_help()

    assert res == "p____"
    assert game.good_props == ["p"]
    assert game.use_clue is True

    with pytest.raises(ValueError):
        game.ask_for_help()


def test_ask_for_help_wins():
    game = Hangman(6, "a")
    res = game.ask_for_help()

    assert res == "a"
    assert game.status == "won"


def test_hangman_imgs_path():
    game = Hangman(6, "pomme")
    assert game.hangman_imgs_path() == "1.png"

    game.play_turn("z")
    assert game.hangman_imgs_path() == "2.png"

    game = Hangman(0, "pomme")
    assert game.hangman_imgs_path() == "7.png"


def test_timer_expired():
    game = Hangman(6, "pomme", difficulty="hard")
    game.time = time.monotonic() - 61

    with pytest.raises(ValueError):
        game.play_turn("p")

    assert game.status == "lost"