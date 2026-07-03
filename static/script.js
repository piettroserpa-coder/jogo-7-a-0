// ===== ESTADO DO JOGO =====
const GameState = {
    gameId: null,
    draftPool: [],
    myTeam: [],
    currentRound: 0,
    availableTrades: 3,
    chemistry: 0,
    selectedPlayers: new Set(),
    matchIndex: 0,
    isSimulating: false,
    matchTimer: null,
    timerSeconds: 0
};

// ===== ELEMENTOS DOM =====
const DOM = {
    loadingScreen: document.getElementById('loadingScreen'),
    mainContainer: document.getElementById('mainContainer'),
    draftPool: document.getElementById('draftPool'),
    teamGrid: document.getElementById('teamGrid'),
    currentRound: document.getElementById('currentRound'),
    availableTrades: document.getElementById('availableTrades'),
    teamChemistry: document.getElementById('teamChemistry'),
    teamStrength: document.getElementById('teamStrength'),
    teamAccuracy: document.getElementById('teamAccuracy'),
    teamDefense: document.getElementById('teamDefense'),
    newGameBtn: document.getElementById('newGameBtn'),
    resultsModal: document.getElementById('resultsModal'),
    resultsContent: document.getElementById('resultsContent'),
    modalClose: document.querySelector('.close'),
    progressFill: document.getElementById('progressFill'),
    progressText: document.getElementById('progressText'),
    simulationArea: document.getElementById('simulationArea'),
    matchProgress: document.getElementById('matchProgress'),
    homeScore: document.getElementById('homeScore'),
    awayScore: document.getElementById('awayScore'),
    opponentName: document.getElementById('opponentName'),
    timerDisplay: document.getElementById('timerDisplay'),
    matchEvents: document.getElementById('matchEvents'),
    simulateMatchBtn: document.getElementById('simulateMatchBtn'),
    finishLeagueBtn: document.getElementById('finishLeagueBtn')
};

// ===== INICIALIZAÇÃO =====
document.addEventListener('DOMContentLoaded', () => {
    setTimeout(() => {
        DOM.loadingScreen.classList.add('fade-out');
        DOM.mainContainer.style.display = 'block';
        startNewGame();
    }, 1500);

    DOM.newGameBtn.addEventListener('click', startNewGame);
    DOM.simulateMatchBtn.addEventListener('click', simulateNextMatch);
    DOM.finishLeagueBtn.addEventListener('click', finishLeague);
    DOM.modalClose.addEventListener('click', closeModal);
    window.addEventListener('click', (e) => {
        if (e.target === DOM.resultsModal) closeModal();
    });
});

// ===== FUNÇÕES PRINCIPAIS =====
async function startNewGame() {
    try {
        GameState.gameId = null;
        GameState.draftPool = [];
        GameState.myTeam = [];
        GameState.currentRound = 0;
        GameState.availableTrades = 3;
        GameState.selectedPlayers.clear();
        GameState.matchIndex = 0;
        GameState.isSimulating = false;

        if (GameState.matchTimer) {
            clearInterval(GameState.matchTimer);
            GameState.matchTimer = null;
        }

        const response = await fetch('/api/new_game', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });

        const data = await response.json();
        GameState.gameId = data.game_id;
        GameState.draftPool = data.draft_pool;

        renderDraftPool();
        renderTeam();
        updateStats();
        updateProgress();

        DOM.simulationArea.style.display = 'none';
        DOM.simulateMatchBtn.textContent = '⚽ Simular Partida';
        DOM.finishLeagueBtn.style.display = 'none';
        DOM.matchEvents.innerHTML = '<div style="text-align: center; color: rgba(255,255,255,0.2); padding: 0.5rem;">Aguardando início da partida...</div>';
        DOM.homeScore.textContent = '0';
        DOM.awayScore.textContent = '0';
        DOM.timerDisplay.textContent = '00:00';
        DOM.matchProgress.textContent = '0/7';
        DOM.simulateMatchBtn.disabled = false;

    } catch (error) {
        console.error('Erro:', error);
        alert('Erro ao iniciar partida. Tente novamente.');
    }
}

async function selectPlayer(playerId, teamName) {
    if (GameState.myTeam.length >= 11) {
        alert('Seu time já está completo!');
        return;
    }

    if (GameState.selectedPlayers.has(playerId)) {
        alert('Este jogador já foi selecionado!');
        return;
    }

    try {
        const response = await fetch('/api/draft_pick', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                game_id: GameState.gameId,
                player_id: playerId,
                team_name: teamName
            })
        });

        const data = await response.json();

        if (data.error) {
            alert(data.error);
            return;
        }

        GameState.myTeam = data.team;
        GameState.currentRound = data.round;
        GameState.chemistry = data.chemistry;
        GameState.availableTrades = data.available_trades;
        GameState.selectedPlayers.add(playerId);

        renderDraftPool();
        renderTeam();
        updateStats();
        updateProgress();

        if (GameState.myTeam.length >= 11) {
            DOM.simulationArea.style.display = 'block';
            DOM.simulateMatchBtn.style.display = 'inline-block';
            DOM.matchProgress.textContent = '0/7';
        }

    } catch (error) {
        console.error('Erro:', error);
        alert('Erro ao selecionar jogador. Tente novamente.');
    }
}

async function tradePlayer(playerId) {
    if (GameState.availableTrades <= 0) {
        alert('Você já usou todas as suas trocas!');
        return;
    }

    if (!confirm(`Deseja trocar este jogador? Você tem ${GameState.availableTrades} troca(s) restante(s).`)) {
        return;
    }

    try {
        const response = await fetch('/api/trade_player', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                game_id: GameState.gameId,
                player_id: playerId
            })
        });

        const data = await response.json();

        if (data.error) {
            alert(data.error);
            return;
        }

        GameState.myTeam = data.team;
        GameState.chemistry = data.chemistry;
        GameState.availableTrades = data.available_trades;

        renderDraftPool();
        renderTeam();
        updateStats();
        updateProgress();

    } catch (error) {
        console.error('Erro:', error);
        alert('Erro ao trocar jogador. Tente novamente.');
    }
}

async function simulateNextMatch() {
    if (GameState.isSimulating) return;
    if (GameState.matchIndex >= 7) {
        alert('Todas as partidas já foram simuladas!');
        return;
    }

    GameState.isSimulating = true;
    DOM.simulateMatchBtn.disabled = true;
    DOM.simulateMatchBtn.textContent = '⏳ Simulando...';

    try {
        const response = await fetch('/api/simulate_match', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                game_id: GameState.gameId,
                match_index: GameState.matchIndex
            })
        });

        const data = await response.json();

        if (data.error) {
            alert(data.error);
            return;
        }

        await displayMatchWithTimer(data.match);

        GameState.matchIndex++;
        DOM.matchProgress.textContent = `${GameState.matchIndex}/7`;

        if (GameState.matchIndex >= 7) {
            DOM.simulateMatchBtn.style.display = 'none';
            DOM.finishLeagueBtn.style.display = 'inline-block';
            DOM.finishLeagueBtn.textContent = '🏆 Finalizar Liga';
        } else {
            DOM.simulateMatchBtn.textContent = '⚽ Próxima Partida';
            DOM.simulateMatchBtn.disabled = false;
            DOM.matchEvents.innerHTML = '<div style="text-align: center; color: rgba(255,255,255,0.2); padding: 0.5rem;">Aguardando próxima partida...</div>';
        }

    } catch (error) {
        console.error('Erro:', error);
        alert('Erro ao simular partida. Tente novamente.');
    } finally {
        GameState.isSimulating = false;
        if (GameState.matchIndex < 7) {
            DOM.simulateMatchBtn.disabled = false;
            DOM.simulateMatchBtn.textContent = '⚽ Próxima Partida';
        }
    }
}

function displayMatchWithTimer(match) {
    return new Promise((resolve) => {
        DOM.homeScore.textContent = match.home_goals;
        DOM.awayScore.textContent = match.away_goals;
        DOM.opponentName.textContent = `Time ${GameState.matchIndex + 1}`;

        DOM.matchEvents.innerHTML = '';

        let eventIndex = 0;
        const events = match.events || [];
        let seconds = 0;
        const totalDuration = 10;

        const interval = setInterval(() => {
            seconds++;
            const minutes = Math.floor((seconds / totalDuration) * 90);
            const displayMinutes = Math.min(minutes, 90);
            DOM.timerDisplay.textContent = `${String(displayMinutes).padStart(2, '0')}:00`;

            while (eventIndex < events.length && events[eventIndex].minute <= displayMinutes) {
                const event = events[eventIndex];
                addEventToDisplay(event);
                eventIndex++;
            }

            if (seconds >= totalDuration || displayMinutes >= 90) {
                clearInterval(interval);
                DOM.timerDisplay.textContent = '90:00';
                resolve();
            }
        }, 100);
    });
}

function addEventToDisplay(event) {
    const eventDiv = document.createElement('div');
    eventDiv.className = 'event-item';

    let icon = '⚽';
    let color = '#ffd700';
    let label = 'GOL';

    if (event.type === 'goal') {
        icon = '⚽';
        color = '#00c853';
        label = 'GOL';
    } else if (event.type === 'yellow') {
        icon = '🟨';
        color = '#ffd700';
        label = 'Cartão Amarelo';
    } else if (event.type === 'red') {
        icon = '🟥';
        color = '#e94560';
        label = 'Cartão Vermelho';
    }

    const teamLabel = event.team === 'home' ? '🏠' : '✈️';

    eventDiv.innerHTML = `
        <span class="event-minute">${String(event.minute).padStart(2, '0')}'</span>
        <span>${icon}</span>
        <span style="font-weight: 600;">${event.player}</span>
        <span style="opacity: 0.5;">${teamLabel}</span>
        <span style="color: ${color}; font-weight: 700; font-size: 0.7rem;">${label}</span>
    `;

    DOM.matchEvents.appendChild(eventDiv);
    DOM.matchEvents.scrollTop = DOM.matchEvents.scrollHeight;
}

async function finishLeague() {
    if (GameState.matchIndex < 7) {
        alert('Simule todas as partidas primeiro!');
        return;
    }

    try {
        const response = await fetch('/api/finish_league', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ game_id: GameState.gameId })
        });

        const data = await response.json();

        if (data.error) {
            alert(data.error);
            return;
        }

        showResults(data);

    } catch (error) {
        console.error('Erro:', error);
        alert('Erro ao finalizar liga. Tente novamente.');
    }
}

// ===== FUNÇÕES DE RENDERIZAÇÃO =====
function renderDraftPool() {
    if (!GameState.draftPool || GameState.draftPool.length === 0) {
        DOM.draftPool.innerHTML = `
            <div style="text-align: center; padding: 2rem; color: rgba(255,255,255,0.3);">
                <div style="font-size: 3rem;">🏟️</div>
                <p>Carregando times históricos...</p>
            </div>
        `;
        return;
    }

    let html = '';
    let hasPlayers = false;

    GameState.draftPool.forEach(team => {
        const availablePlayers = team.players.filter(p => !GameState.selectedPlayers.has(p.id));
        if (availablePlayers.length === 0) return;
        hasPlayers = true;

        html += `
            <div class="team-card">
                <div class="team-card-header">
                    <span class="team-name">${team.team_name}</span>
                    <span class="team-era">${team.era || 'Histórico'}</span>
                    <span class="team-count">${availablePlayers.length} jogadores</span>
                </div>
                <div class="player-list">
        `;

        availablePlayers.forEach(player => {
            const isSelected = GameState.selectedPlayers.has(player.id);
            html += `
                <div class="player-card ${isSelected ? 'selected' : ''}" 
                     onclick="selectPlayer('${player.id}', '${team.team_name}')"
                     ${isSelected ? 'style="cursor: not-allowed; opacity: 0.5;"' : ''}>
                    <span>${player.icon || '⚽'}</span>
                    <span>${player.name}</span>
                    <span style="font-size: 0.6rem; color: rgba(255,255,255,0.3);">${player.position}</span>
                    ${player.rating ? `<span class="rating">${player.rating}</span>` : ''}
                </div>
            `;
        });

        html += `
                </div>
            </div>
        `;
    });

    if (!hasPlayers) {
        html = `
            <div style="text-align: center; padding: 2rem; color: rgba(255,255,255,0.3);">
                <div style="font-size: 3rem;">✅</div>
                <p>Todos os jogadores foram selecionados!</p>
                <p style="font-size: 0.8rem; margin-top: 0.5rem;">Clique em "Simular Partida" para começar a liga.</p>
            </div>
        `;
    }

    DOM.draftPool.innerHTML = html;
}

function renderTeam() {
    const positions = [
        { pos: 'GK', label: 'Goleiro' },
        { pos: 'LB', label: 'Lateral E' },
        { pos: 'CB', label: 'Zagueiro' },
        { pos: 'CB', label: 'Zagueiro' },
        { pos: 'RB', label: 'Lateral D' },
        { pos: 'CM', label: 'Volante' },
        { pos: 'CM', label: 'Meia' },
        { pos: 'AM', label: 'Meia-Atacante' },
        { pos: 'LW', label: 'Ponta E' },
        { pos: 'FW', label: 'Atacante' },
        { pos: 'RW', label: 'Ponta D' }
    ];

    let html = '';

    for (let i = 0; i < 11; i++) {
        const player = GameState.myTeam[i] || null;
        const posInfo = positions[i] || { pos: '?', label: 'Posição' };

        if (player) {
            html += `
                <div class="team-player-slot filled">
                    <div class="slot-icon">${player.icon || '⚽'}</div>
                    <div class="slot-name">${player.name}</div>
                    <div class="slot-position">${player.position}</div>
                    <button class="remove-btn" onclick="tradePlayer('${player.id}')" title="Trocar jogador">✕</button>
                </div>
            `;
        } else {
            html += `
                <div class="team-player-slot empty">
                    <div class="slot-icon">➕</div>
                    <div class="slot-name">${posInfo.label}</div>
                    <div class="slot-position">${posInfo.pos}</div>
                </div>
            `;
        }
    }

    DOM.teamGrid.innerHTML = html;
}

function updateStats() {
    DOM.currentRound.textContent = `${GameState.currentRound}/11`;
    DOM.availableTrades.textContent = GameState.availableTrades;
    DOM.teamChemistry.textContent = `${GameState.chemistry}%`;

    if (GameState.myTeam.length > 0) {
        let strength = 0, accuracy = 0, defense = 0, count = 0;

        GameState.myTeam.forEach(player => {
            if (player.attributes) {
                const attrs = player.attributes;
                strength += (attrs.finishing || 0) * 0.25 + (attrs.physical || 0) * 0.15 + (attrs.speed || 0) * 0.15;
                accuracy += attrs.passing || 0;
                defense += attrs.defense || 0;
                count++;
            }
        });

        if (count > 0) {
            DOM.teamStrength.textContent = Math.round(strength / count);
            DOM.teamAccuracy.textContent = `${Math.round(accuracy / count)}%`;
            DOM.teamDefense.textContent = Math.round(defense / count);
        }
    } else {
        DOM.teamStrength.textContent = '0';
        DOM.teamAccuracy.textContent = '0%';
        DOM.teamDefense.textContent = '0';
    }
}

function updateProgress() {
    const progress = (GameState.myTeam.length / 11) * 100;
    DOM.progressFill.style.width = `${progress}%`;
    DOM.progressText.textContent = `${GameState.myTeam.length}/11 jogadores`;
}

// ===== FUNÇÕES DE RESULTADOS =====
function showResults(data) {
    const matchesHtml = data.matches.map((match, index) => `
        <div class="result-item">
            <span class="label">Partida ${index + 1}</span>
            <span class="value ${match.home_goals > match.away_goals ? 'win' : match.home_goals === match.away_goals ? '' : 'loss'}">
                ${match.home_goals} x ${match.away_goals}
            </span>
        </div>
    `).join('');

    let html = `
        <div class="results-grid">
            <div class="result-item" style="background: rgba(255,215,0,0.05); border-color: var(--gold);">
                <span class="label">🏆 Posição Final</span>
                <span class="value" style="font-size: 1.5rem;">${data.final_position}º lugar</span>
            </div>
            <div class="result-item">
                <span class="label">📊 Pontos</span>
                <span class="value">${data.points}</span>
            </div>
            <div class="result-item">
                <span class="label">⚽ Gols Marcados</span>
                <span class="value">${data.goals_for}</span>
            </div>
            <div class="result-item">
                <span class="label">🥅 Gols Sofridos</span>
                <span class="value">${data.goals_against}</span>
            </div>
            <div class="result-item">
                <span class="label">✅ Vitórias</span>
                <span class="value win">${data.wins}</span>
            </div>
            <div class="result-item">
                <span class="label">➖ Empates</span>
                <span class="value">${data.draws}</span>
            </div>
            <div class="result-item">
                <span class="label">❌ Derrotas</span>
                <span class="value loss">${data.losses}</span>
            </div>
        </div>
        <div style="margin-top: 1.5rem;">
            <h4 style="color: var(--gold); margin-bottom: 0.5rem;">📋 Detalhes das Partidas</h4>
            ${matchesHtml}
        </div>
        <div style="margin-top: 1.5rem; text-align: center; display: flex; gap: 1rem; justify-content: center; flex-wrap: wrap;">
            <button class="btn btn-primary" onclick="closeModal(); startNewGame();">
                🔄 Nova Partida
            </button>
            <button class="btn" onclick="closeModal();" style="background: rgba(255,255,255,0.1); color: white;">
                ✕ Fechar
            </button>
        </div>
    `;

    DOM.resultsContent.innerHTML = html;
    DOM.resultsModal.classList.add('active');
}

function closeModal() {
    DOM.resultsModal.classList.remove('active');
}

// ===== EXPORTA FUNÇÕES GLOBAIS =====
window.selectPlayer = selectPlayer;
window.tradePlayer = tradePlayer;
window.startNewGame = startNewGame;
window.simulateNextMatch = simulateNextMatch;
window.finishLeague = finishLeague;
window.closeModal = closeModal;