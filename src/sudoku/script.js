let currentGameId = null;

// Fonction pour appeler la route Python qui crée la partie
async function startGame() {
    const difficulty = document.getElementById('difficulty').value;

    const response = await fetch('/api/sudoku/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ difficulty: difficulty })
    });
    const data = await response.json();

    currentGameId = data.game_id;

    // Met à jour l'interface web
    drawBoard(data.grid);
    document.getElementById('game-area').hidden = false;
    document.getElementById('win-message').hidden = true;
    document.getElementById('status').hidden = false;
    document.getElementById('status').textContent = 'Remplissez les cases vides de 1 à 9.';
}

// Fonction pour afficher la grille (0 = case vide)
function drawBoard(grid) {
    const board = document.getElementById('board');
    board.innerHTML = '';

    grid.forEach(row => {
        row.forEach(value => {
            const cell = document.createElement('input');
            cell.className = 'cell';
            cell.maxLength = 1;
            cell.inputMode = 'numeric';

            if (value !== 0) {
                cell.value = value;
                cell.readOnly = true;
                cell.classList.add('given');
            } else {
                // N'accepte que les chiffres de 1 à 9
                cell.addEventListener('input', () => {
                    cell.value = cell.value.replace(/[^1-9]/g, '');
                    cell.classList.remove('error');
                });
            }

            board.appendChild(cell);
        });
    });
}

// Fonction pour lire la grille du joueur sous forme de liste 9 x 9
function readBoard() {
    const cells = document.querySelectorAll('#board .cell');
    const board = [];

    cells.forEach((cell, index) => {
        if (index % 9 === 0) {
            board.push([]);
        }
        board[board.length - 1].push(Number(cell.value) || 0);
    });

    return board;
}

// Fonction pour envoyer la grille au code Python
async function checkSolution() {
    const status = document.getElementById('status');

    try {
        const response = await fetch(`/api/sudoku/${currentGameId}/check`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ board: readBoard() })
        });
        const data = await response.json();

        if (!response.ok) {
            status.textContent = data.detail || 'Erreur lors de la vérification.';
            return;
        }

        showResult(data);
    }
    catch (error) {
        console.error('Erreur :', error);
        status.textContent = 'Erreur de connexion au serveur.';
    }
}

// Fonction pour surligner les erreurs en rouge, ou toute la grille en vert si gagné
function showResult(data) {
    const cells = document.querySelectorAll('#board .cell');
    const status = document.getElementById('status');

    cells.forEach(cell => cell.classList.remove('error'));
    data.errors.forEach(([row, col]) => cells[row * 9 + col].classList.add('error'));

    if (data.status === 'won') {
        cells.forEach(cell => {
            cell.classList.add('won');
            cell.readOnly = true;
        });
        status.hidden = true;
        document.getElementById('win-message').hidden = false;
    } else if (data.errors.length > 0) {
        const n = data.errors.length;
        status.textContent = `${n} erreur${n > 1 ? 's' : ''} détectée${n > 1 ? 's' : ''} dans la grille.`;
    } else {
        status.textContent = 'Aucune erreur pour le moment, continuez !';
    }
}