let currentGameId = null;

// Fonction pour appeler la route Python qui crée la partie
async function startGame() {
    const response = await fetch('/api/mastermind/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ n_colors: 6, code_length: 4, max_attempts: 10 })
    });
    const data = await response.json();

    currentGameId = data.game_id;

    // Réinitialise et met à jour l'interface web
    document.getElementById('game-area').hidden = false;
    document.getElementById('results').innerHTML = '<div class="log">Partie commencée !</div>';
    document.getElementById('status').textContent = 'Partie en cours, entrez 4 chiffres séparés par des points.';
    document.getElementById('status').className = 'status';

    const input = document.getElementById('guess-input');
    input.value = '';
    input.disabled = false;
    document.getElementById('submit-btn').disabled = false;
    document.getElementById('restart-btn').hidden = true;
    input.focus();
}

startGame();

// Fonction pour envoyer la combinaison au code Python
async function submitGuess(event) {
    event.preventDefault();
    const inputEl = document.getElementById('guess-input');
    const status = document.getElementById('status');
    const input = inputEl.value.trim();

    // Transforme le texte "0.1.2.3" en tableau d'entiers [0, 1, 2, 3]
    const guessArray = input.split('.').map(Number);

    try {
        const response = await fetch(`/api/mastermind/${currentGameId}/guess`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ guess: guessArray })
        });
        const data = await response.json();

        if (response.ok) {
            const resultsDiv = document.getElementById('results');
            const resultText = `Tentative [${guessArray.join(', ')}] : ${data.exact_matches} bien placés, ${data.misplaced_matches} mal placés. (Reste ${data.attempts_left} essais)`;

            resultsDiv.innerHTML += `<div class="log">${resultText}</div>`;
            inputEl.value = '';

            if (data.status === 'won') {
                resultsDiv.innerHTML += `<div class="log log-won"><b>Gagné ! Code trouvé.</b></div>`;
                status.textContent = 'Bravo ! Vous avez trouvé la combinaison secrète !';
                status.className = 'win-message';
                endGame();
            } else if (data.status === 'lost') {
                resultsDiv.innerHTML += `<div class="log log-lost"><b>Perdu ! Essais épuisés.</b></div>`;
                status.textContent = 'Dommage, vous avez épuisé tous vos essais.';
                endGame();
            } else {
                status.textContent = `Essais restants : ${data.attempts_left}`;
                inputEl.focus();
            }
        } else {
            status.textContent = `Erreur : ${data.detail || 'Proposition invalide'}`;
        }
    } catch (error) {
        console.error("Erreur lors de l'envoi de la proposition :", error);
        status.textContent = "Erreur de connexion au serveur.";
    }
}

function endGame() {
    document.getElementById('guess-input').disabled = true;
    document.getElementById('submit-btn').disabled = true;
    document.getElementById('restart-btn').hidden = false;
}