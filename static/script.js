// Stocker l'état des challenges
const challengeState = {
    solved: new Set(JSON.parse(localStorage.getItem('solvedChallenges') || '[]')),
    cooldowns: new Map(JSON.parse(localStorage.getItem('cooldowns') || '[]'))
};

// Charger les challenges au chargement de la page
document.addEventListener('DOMContentLoaded', async () => {
    await loadChallenges();
    // Restaurer les challenges résolus
    restoreSolvedChallenges();
});

// Charger les challenges depuis l'API
async function loadChallenges() {
    try {
        const response = await fetch('/api/challenges');
        const challenges = await response.json();

        const container = document.getElementById('challenges-container');
        container.innerHTML = '';

        challenges.forEach(challenge => {
            const box = createChallengeBox(challenge);
            container.appendChild(box);
        });
    } catch (error) {
        console.error('Erreur lors du chargement des challenges:', error);
    }
}

// Créer une box de challenge
function createChallengeBox(challenge) {
    const box = document.createElement('div');
    box.className = 'challenge-box';
    box.id = `challenge-${challenge.id}`;

    const isSolved = challengeState.solved.has(challenge.id);

    box.innerHTML = `
        ${isSolved ? '<div class="solved-badge">✓ RÉSOLU</div>' : ''}
        <div class="difficulty-badge difficulty-${challenge.difficulty.toLowerCase()}">${challenge.difficulty}</div>
        <div class="challenge-title">${challenge.title}</div>
        <div class="challenge-description">${challenge.description}</div>
        <div class="format-box">Format: <code>${challenge.format}</code></div>
        <div class="challenge-input-group">
            <input 
                type="text" 
                class="flag-input" 
                placeholder="Entrez le flag..."
                ${isSolved ? 'disabled' : ''}
            >
            <button 
                class="challenge-button" 
                ${isSolved ? 'disabled' : ''}
                onclick="submitFlag('${challenge.id}', this)"
            >
                ${isSolved ? '✓ Résolu' : 'Soumettre'}
            </button>
            <button 
                class="hints-button"
                onclick="toggleHints('${challenge.id}')"
                title="Afficher les indices"
            >
                💡 Indices
            </button>
        </div>
        <div class="hints-container" id="hints-${challenge.id}">
            <div class="hints-loading">Chargement de l'indice...</div>
        </div>
        <div class="challenge-message"></div>
        ${challengeState.cooldowns.has(challenge.id) ? '<div class="cooldown-timer"></div>' : ''}
    `;

    if (isSolved) {
        box.classList.add('solved');
        const input = box.querySelector('.flag-input');
        const button = box.querySelector('.challenge-button');
        input.disabled = true;
        button.disabled = true;
    }

    return box;
}

// Restaurer l'apparence des challenges résolus
function restoreSolvedChallenges() {
    challengeState.solved.forEach(challengeId => {
        const box = document.getElementById(`challenge-${challengeId}`);
        if (box) {
            box.classList.add('solved');
            const input = box.querySelector('.flag-input');
            const button = box.querySelector('.challenge-button');
            input.disabled = true;
            button.disabled = true;
        }
    });

    // Mettre à jour les cooldowns
    challengeState.cooldowns.forEach((endTime, challengeId) => {
        updateCooldownDisplay(challengeId, endTime);
    });
}

// Soumettre un flag
async function submitFlag(challengeId, button) {
    const box = document.getElementById(`challenge-${challengeId}`);
    const input = box.querySelector('.flag-input');
    const messageDiv = box.querySelector('.challenge-message');
    const flag = input.value.trim();

    if (!flag) {
        showMessage(messageDiv, 'Veuillez entrer un flag', 'error');
        return;
    }

    // Désactiver le bouton pendant la requête
    button.disabled = true;
    messageDiv.textContent = 'Envoi...';
    messageDiv.className = 'challenge-message loading';

    try {
        const response = await fetch('/api/submit', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                challenge_id: challengeId,
                flag: flag
            })
        });

        const data = await response.json();

        if (response.status === 429) {
            // Cooldown active
            const remainingTime = Math.ceil(data.cooldown);
            showMessage(messageDiv, data.message, 'error');
            startCooldown(challengeId, remainingTime, button);
        } else if (data.success) {
            // Flag correct!
            showMessage(messageDiv, data.message, 'success');
            challengeState.solved.add(challengeId);
            saveSolvedChallenges();

            // Changer la couleur de la box en vert
            box.classList.add('solved');
            input.disabled = true;

            // Mettre à jour le bouton
            button.textContent = '✓ Résolu';
            button.disabled = true;

            // Ajouter un badge
            if (!box.querySelector('.solved-badge')) {
                const badge = document.createElement('div');
                badge.className = 'solved-badge';
                badge.textContent = '✓ RÉSOLU';
                box.insertBefore(badge, box.firstChild);
            }
        } else {
            // Mauvais flag
            showMessage(messageDiv, data.message, 'error');
            button.disabled = false;
        }
    } catch (error) {
        console.error('Erreur lors de la soumission:', error);
        showMessage(messageDiv, 'Erreur de connexion', 'error');
        button.disabled = false;
    }
}

// Afficher un message
function showMessage(messageDiv, message, type) {
    messageDiv.textContent = message;
    messageDiv.className = `challenge-message ${type}`;
}

// Démarrer un cooldown
function startCooldown(challengeId, seconds, button) {
    const box = document.getElementById(`challenge-${challengeId}`);
    const input = box.querySelector('.flag-input');
    let cooldownTimer = box.querySelector('.cooldown-timer');

    if (!cooldownTimer) {
        cooldownTimer = document.createElement('div');
        cooldownTimer.className = 'cooldown-timer';
        box.appendChild(cooldownTimer);
    }

    button.disabled = true;
    input.disabled = true;

    const endTime = Date.now() + (seconds * 1000);
    challengeState.cooldowns.set(challengeId, endTime);
    saveCooldowns();

    updateCooldownDisplay(challengeId, endTime);
}

// Mettre à jour l'affichage du cooldown
function updateCooldownDisplay(challengeId, endTime) {
    const box = document.getElementById(`challenge-${challengeId}`);
    if (!box) return;

    const cooldownTimer = box.querySelector('.cooldown-timer');
    const button = box.querySelector('.challenge-button');
    const input = box.querySelector('.flag-input');

    const updateTimer = () => {
        const remaining = Math.max(0, Math.ceil((endTime - Date.now()) / 1000));

        if (remaining > 0) {
            cooldownTimer.textContent = `⏱️ Cooldown: ${remaining}s`;
            button.disabled = true;
            input.disabled = true;
            setTimeout(updateTimer, 100);
        } else {
            // Cooldown terminé
            cooldownTimer.textContent = '';
            button.disabled = false;
            input.disabled = false;
            challengeState.cooldowns.delete(challengeId);
            saveCooldowns();
        }
    };

    updateTimer();
}

// Sauvegarder les challenges résolus
function saveSolvedChallenges() {
    localStorage.setItem('solvedChallenges', JSON.stringify(Array.from(challengeState.solved)));
}

// Sauvegarder les cooldowns
function saveCooldowns() {
    localStorage.setItem('cooldowns', JSON.stringify(Array.from(challengeState.cooldowns)));
}

// Afficher/masquer les indices
function toggleHints(challengeId) {
    const hintsContainer = document.getElementById(`hints-${challengeId}`);
    const hintsButton = document.querySelector(`#challenge-${challengeId} .hints-button`);
    
    if (hintsContainer.classList.contains('show')) {
        hintsContainer.classList.remove('show');
        hintsButton.style.background = '';
    } else {
        loadHints(challengeId);
        hintsContainer.classList.add('show');
        hintsButton.style.background = 'linear-gradient(45deg, #fbbf24, #34d399)';
    }
}

// Charger les indices d'un challenge
async function loadHints(challengeId) {
    const hintsContainer = document.getElementById(`hints-${challengeId}`);
    
    // Si déjà chargés, ne pas recharger
    if (hintsContainer.dataset.loaded === 'true') {
        return;
    }
    
    try {
        const response = await fetch(`/api/hints/${challengeId}`);
        const data = await response.json();
        
        if (data.success) {
            displayHints(challengeId, data.hint);
            hintsContainer.dataset.loaded = 'true';
        } else {
            hintsContainer.innerHTML = '<div class="hints-error">Erreur lors du chargement de l\'indice</div>';
        }
    } catch (error) {
        console.error('Erreur lors du chargement de l\'indice:', error);
        hintsContainer.innerHTML = '<div class="hints-error">Erreur de connexion</div>';
    }
}

// Afficher l'indice
function displayHints(challengeId, hint) {
    const hintsContainer = document.getElementById(`hints-${challengeId}`);
    
    hintsContainer.innerHTML = `
        <div class="hint-item">
            <div class="hint-number">💡 Indice</div>
            <div class="hint-text">${hint}</div>
        </div>
    `;
}
