const keyboard = document.getElementById('keyboard');
const word = document.getElementById('word');
const input = document.getElementById('guess');
const clue = document.getElementById('clue');
const message = document.getElementById('message');
const timer = document.getElementById('timer');
const start = document.getElementById('start');
let gameId;
let interval;

for (const letter of 'abcdefghijklmnopqrstuvwxyz') { //le clavier reste le même entre deux parties
    const key = document.createElement('button');
    key.className = 'key-btn';
    key.textContent = letter;
    key.onclick = () => play('guess', letter);
    keyboard.appendChild(key); }

async function send(path, body) {
    const response = await fetch('/api/hangman/' + path, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(body) });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail);
    return data; }

async function startGame() {
    const difficulty = document.getElementById('difficulty').value;
    const data = await send('create', {HP: 6, difficulty});
    gameId = data.game_id;
    document.getElementById('game').hidden = false;
    input.value = '';
    input.disabled = false;
    document.getElementById('submit').disabled = false;
    clue.disabled = false;
    start.textContent = 'Rejouer';
    updateGame(data);
    startTimer(difficulty); }

function startTimer(difficulty) {
    clearInterval(interval);
    timer.textContent = '';
    if (difficulty === 'easy') return;

    let seconds = difficulty === 'hard' ? 60 : 90;
    timer.textContent = seconds + ' s';
    interval = setInterval(() => {
        seconds--;
        timer.textContent = seconds + ' s';
        if (seconds === 0) endGame('Tic Tac Tic Tac, le temps est écoulé !'); }, 1000); }

function submitWord(event) {
    event.preventDefault();
    const guess = input.value.trim().toLowerCase();
    if (guess) play('guess-word', guess); }

async function play(action, prop) {
    if (!gameId) return;
    try {
        const data = await send(gameId + '/' + action, {prop});
        if (gameId) {
            if (action === 'help') clue.disabled = true;
            if (action === 'guess-word') input.value = '';
            updateGame(data);
            if (action === 'guess-word' && data.status === 'playing') message.textContent = 'Raté, ce n\'est pas le mot.'; } }
    catch (error) {
        if (gameId) message.textContent = error.message; } }

function updateGame(data) {
    document.getElementById('hp').textContent = data.HP;
    word.textContent = '';
    for (const letter of data.masked_word) {
        const box = document.createElement('span');
        box.className = 'hangman-char';
        if (letter !== '_') {
            box.textContent = letter;
            box.classList.add('revealed'); }
        word.appendChild(box); }

    const good = data.good_props || []; //la création ne renvoie pas les lettres jouées
    const bad = data.bad_props || [];
    for (const key of keyboard.children) {
        const letter = key.textContent;
        key.classList.toggle('good', good.includes(letter));
        key.classList.toggle('bad', bad.includes(letter));
        key.disabled = good.includes(letter) || bad.includes(letter); }

    message.className = 'status'; //remet le style normal après une victoire
    message.textContent = 'Proposez une lettre.';
    if (data.status === 'won') {
        endGame('Bravo !');
        message.className = 'win-message'; }
    if (data.status === 'lost') endGame('Perdu ! Le mot était ' + data.secret + '.'); }

function endGame(text) {
    clearInterval(interval);
    gameId = null;
    message.textContent = text;
    input.disabled = true;
    clue.disabled = true;
    document.getElementById('submit').disabled = true;
    for (const key of keyboard.children) key.disabled = true; }