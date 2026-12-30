let currentGameId = null;

// Fonction pour appeler la route Python qui crée la partie
async function startGame() {
    const response = await fetch('/api/wordle/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ word_length: 5, max_attempts: 6 })
    });
    const data = await response.json();

    currentGameId = data.game_id;

    // Réinitialise le jeu
    document.getElementById('board').innerHTML = '';
    document.getElementById('game-area').hidden = false;
    document.getElementById('status').textContent = 'À vous de jouer !';
    document.getElementById('status').className = 'status';

    const input = document.getElementById('guess-input');
    input.value = '';
    input.disabled = false;
    document.getElementById('submit-btn').disabled = false;
    document.getElementById('restart-btn').hidden = true;
    input.focus();
}

startGame();

// Fonction pour envoyer la proposition au code Python
async function submitGuess(event) {
    event.preventDefault();
    const raw_guess = document.getElementById('guess-input');
    const input = raw_guess.value.trim().toLowerCase();

    try {
        const response = await fetch(`/api/wordle/${currentGameId}/guess`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ guess: input })
        });
        const data = await response.json();

        if (!response.ok) {
            document.getElementById('status').textContent =
                data.detail || "Proposition invalide";
            return;
        }

        raw_guess.value = '';
        updateBoard(data);
    }
    catch (error) {
        console.error("Erreur lors de l'envoi de la proposition :", error);
        document.getElementById('status').textContent = "Erreur. Assurez-vous que le mot testé soit un mot anglais valide.";
    }
}

// Fonction pour mettre à jour la grille de jeu
function updateBoard(data) {
    const board = document.getElementById('board');
    const status = document.getElementById('status');

    // Met à jour la grille de jeu
    const guessRow = document.createElement('div');
    guessRow.className = 'guess-row';
    board.appendChild(guessRow);

    // S'assure que l'ordre des lettres est correct
    const entries = Object.entries(data.wordle_result)
        .sort(([indexA], [indexB]) => Number(indexA) - Number(indexB));

    // Affiche chaque lettre avec la couleur correspondante
    entries.forEach(([index, letterInfo]) => {
        const [letter, emoji] = Object.entries(letterInfo)[0];

        const colorClass = {
            "🟩": "correct",
            "🟧": "present",
            "⬛": "absent"
        }[emoji] || "absent";

        const letterDiv = document.createElement("div");
        letterDiv.className = `letter ${colorClass}`;
        letterDiv.textContent = letter;
        guessRow.appendChild(letterDiv);
    });

    // Met à jour le message d'état et gère la fin de partie
    if (data.status === "won") {
        status.textContent = "Félicitations, vous avez trouvé le mot !";
        status.className = "win-message";
        endGame();
    } else if (data.status === "lost") {
        status.textContent = "Dommage ! Vous avez épuisé tous vos essais... Le mot était : " + data.correct_word;
        endGame();
    } else {
        status.textContent = `Essais restants : ${6 - data.attempts}`;
        document.getElementById('guess-input').focus();
    }
}

function endGame() {
    document.getElementById('guess-input').disabled = true;
    document.getElementById('submit-btn').disabled = true;
    document.getElementById('restart-btn').hidden = false;
}