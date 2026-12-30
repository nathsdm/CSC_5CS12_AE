let currentGameId = null;
let timerInterval = null;
let timeLeft = 0;

const ALPHABET = 'abcdefghijklmnopqrstuvwxyz'.split('');

function buildKeyboard() {
    const keyboard = document.getElementById('keyboard');
    keyboard.innerHTML = '';

    ALPHABET.forEach(letter => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'key-btn';
        btn.id = `key-${letter}`;
        btn.textContent = letter;
        btn.onclick = () => playLetter(letter);
        keyboard.appendChild(btn);
    });
}

function renderWord(maskedWord) {
    const container = document.getElementById('word-display');
    container.innerHTML = '';

    maskedWord.split('').forEach(char => {
        const box = document.createElement('div');
        box.className = char === '_' ? 'hangman-char' : 'hangman-char revealed';
        box.textContent = char === '_' ? '' : char;
        container.appendChild(box);
    });
}

function startTimer(difficulty) {
    clearInterval(timerInterval);
    const badge = document.getElementById('timer-badge');
    const display = document.getElementById('timer-display');

    if (difficulty === 'easy') {
        badge.hidden = true;
        return;
    }

    timeLeft = difficulty === 'hard' ? 60 : 90;
    display.textContent = timeLeft;
    badge.hidden = false;

    timerInterval = setInterval(() => {
        timeLeft--;
        display.textContent = Math.max(0, timeLeft);
        if (timeLeft <= 0) {
            clearInterval(timerInterval);
            document.getElementById('status').textContent = 'Temps écoulé ! Partie perdue.';
            endGame();
        }
    }, 1000);
}

// Création d'une partie (adapte les champs si ton endpoint n'attend que { HP: 6 })
async function startGame() {
    const difficulty = document.getElementById('difficulty').value;

    try {
        const response = await fetch('/api/hangman/create', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ HP: 6, difficulty: difficulty })
        });
        const data = await response.json();

        currentGameId = data.game_id;
        buildKeyboard();
        renderWord(data.masked_word || '____');

        document.getElementById('game-area').hidden = false;
        document.getElementById('hp-display').textContent = data.HP ?? 6;
        document.getElementById('status').textContent = 'Proposez une lettre, je vous dirai si elle est dans mon mot !';
        document.getElementById('status').className = 'status';
        document.getElementById('clue-btn').disabled = false;
        document.getElementById('clue-btn').textContent = 'Indice (1 par partie)';
        document.getElementById('clue-btn').style.backgroundColor = '';
        document.getElementById('restart-btn').hidden = true;

        startTimer(difficulty);
    } catch (error) {
        console.error('Erreur lors de la création de la partie :', error);
    }
}

// Jouer une lettre (correspond à HangmanInput(prop=...))
async function playLetter(letter) {
    if (!currentGameId) return;

    try {
        const response = await fetch(`/api/hangman/${currentGameId}/guess`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prop: letter })
        });
        const data = await response.json();

        if (!response.ok) {
            document.getElementById('status').textContent = data.detail || 'Action invalide.';
            return;
        }

        updateGameState(data, letter);
    } catch (error) {
        console.error('Erreur :', error);
    }
}

// Demander un indice
async function askForHelp() {
    if (!currentGameId) return;

    try {
        const response = await fetch(`/api/hangman/${currentGameId}/help`, {
            method: 'POST'
        });
        const data = await response.json();

        if (!response.ok || data.detail === 'Indice déjà utilisé ou partie terminée') {
            document.getElementById('status').textContent = data.detail || 'Indice déjà utilisé.';
            return;
        }

        document.getElementById('clue-btn').disabled = true;
        document.getElementById('clue-btn').textContent = 'Indice utilisé';
        document.getElementById('clue-btn').style.backgroundColor = 'var(--gray-dark)';
        updateGameState(data);
    } catch (error) {
        console.error('Erreur :', error);
    }
}

function updateGameState(data, playedLetter = null) {
    const status = document.getElementById('status');

    if (data.masked_word) {
        renderWord(data.masked_word);
    }
    if (data.HP !== undefined) {
        document.getElementById('hp-display').textContent = data.HP;
    }

    // Met à jour la couleur des touches du clavier
    if (Array.isArray(data.good_props)) {
        data.good_props.forEach(l => {
            const btn = document.getElementById(`key-${l}`);
            if (btn) { btn.classList.add('good'); btn.disabled = true; }
        });
    }
    if (Array.isArray(data.bad_props)) {
        data.bad_props.forEach(l => {
            const btn = document.getElementById(`key-${l}`);
            if (btn) { btn.classList.add('bad'); btn.disabled = true; }
        });
    }
    if (playedLetter) {
        const btn = document.getElementById(`key-${playedLetter}`);
        if (btn) btn.disabled = true;
    }

    if (data.status === 'won') {
        status.textContent = 'Bravo ! Vous avez trouvé le mot !';
        status.className = 'win-message';
        endGame();
    } else if (data.status === 'lost') {
        status.textContent = data.secret
            ? `Perdu ! Le mot était : ${data.secret.toUpperCase()}`
            : 'Dommage ! Vous avez perdu.';
        endGame();
    } else {
        status.textContent = `Il vous reste ${data.HP ?? '?'} points de vie.`;
    }
}

function endGame() {
    clearInterval(timerInterval);
    document.querySelectorAll('.key-btn').forEach(btn => btn.disabled = true);
    document.getElementById('clue-btn').disabled = true;
    document.getElementById('restart-btn').hidden = false;
}