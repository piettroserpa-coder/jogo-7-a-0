from flask import Flask, render_template, jsonify, request, send_from_directory
from flask_cors import CORS
import random
import uuid
from datetime import datetime
import json

app = Flask(__name__, 
            static_folder='static',
            template_folder='templates')
app.secret_key = 'legends_draft_super_secret_key_2026'
CORS(app)

# ===== BANCO DE DADOS DE JOGADORES (300+ JOGADORES) =====
PLAYERS_DB = {
    # ===== PALMEIRAS =====
    "palmeiras": [
        {"id": "prass", "name": "Fernando Prass", "position": "GOL", "team": "Palmeiras", "era": "2016", "icon": "🧤", "rating": 85},
        {"id": "jean_pal", "name": "Jean", "position": "LD", "team": "Palmeiras", "era": "2016", "icon": "🏃", "rating": 82},
        {"id": "mina", "name": "Yerry Mina", "position": "ZAG", "team": "Palmeiras", "era": "2016", "icon": "🏰", "rating": 86},
        {"id": "dracena", "name": "Edu Dracena", "position": "ZAG", "team": "Palmeiras", "era": "2016", "icon": "🏰", "rating": 83},
        {"id": "ze_roberto", "name": "Zé Roberto", "position": "LE", "team": "Palmeiras", "era": "2016", "icon": "🛡️", "rating": 83},
        {"id": "felipe_melo", "name": "Felipe Melo", "position": "VOL", "team": "Palmeiras", "era": "2016", "icon": "💪", "rating": 85},
        {"id": "thiago_santos", "name": "Thiago Santos", "position": "VOL", "team": "Palmeiras", "era": "2016", "icon": "💪", "rating": 80},
        {"id": "cleiton_xavier", "name": "Cleiton Xavier", "position": "MC", "team": "Palmeiras", "era": "2016", "icon": "⚡", "rating": 82},
        {"id": "roger_guedes", "name": "Róger Guedes", "position": "ATA", "team": "Palmeiras", "era": "2016", "icon": "🔥", "rating": 84},
        {"id": "gabriel_jesus", "name": "Gabriel Jesus", "position": "ATA", "team": "Palmeiras", "era": "2016", "icon": "👑", "rating": 92},
    ],
    "santos": [
        {"id": "pele", "name": "Pelé", "position": "ATA", "team": "Santos", "era": "60s", "icon": "👑", "rating": 99},
        {"id": "neymar", "name": "Neymar Jr", "position": "ATA", "team": "Santos", "era": "10s", "icon": "✨", "rating": 94},
        {"id": "pepe_santos", "name": "Pepe", "position": "ATA", "team": "Santos", "era": "60s", "icon": "⚡", "rating": 89},
        {"id": "zito", "name": "Zito", "position": "VOL", "team": "Santos", "era": "60s", "icon": "🛡️", "rating": 85},
        {"id": "mauro_ramos", "name": "Mauro Ramos", "position": "ZAG", "team": "Santos", "era": "60s", "icon": "🏰", "rating": 89},
        {"id": "gilmar", "name": "Gilmar", "position": "GOL", "team": "Santos", "era": "60s", "icon": "🧤", "rating": 86},
        {"id": "robinho_santos", "name": "Robinho", "position": "ATA", "team": "Santos", "era": "00s", "icon": "✨", "rating": 85},
        {"id": "ganso", "name": "Paulo Henrique Ganso", "position": "MEI", "team": "Santos", "era": "10s", "icon": "🧠", "rating": 86},
    ],
    "flamengo": [
        {"id": "zico_fla", "name": "Zico", "position": "MEI", "team": "Flamengo", "era": "80s", "icon": "⚡", "rating": 97},
        {"id": "junior", "name": "Júnior", "position": "LE", "team": "Flamengo", "era": "80s", "icon": "🛡️", "rating": 86},
        {"id": "andrade", "name": "Andrade", "position": "VOL", "team": "Flamengo", "era": "80s", "icon": "💪", "rating": 83},
        {"id": "leandro", "name": "Leandro", "position": "LD", "team": "Flamengo", "era": "80s", "icon": "🏃", "rating": 85},
        {"id": "nunes", "name": "Nunes", "position": "ATA", "team": "Flamengo", "era": "80s", "icon": "🎯", "rating": 88},
        {"id": "mozer", "name": "Mozer", "position": "ZAG", "team": "Flamengo", "era": "80s", "icon": "🏰", "rating": 86},
        {"id": "arrascaeta", "name": "Arrascaeta", "position": "MEI", "team": "Flamengo", "era": "20s", "icon": "✨", "rating": 89},
        {"id": "gabigol", "name": "Gabriel Barbosa", "position": "ATA", "team": "Flamengo", "era": "20s", "icon": "🐯", "rating": 91},
    ],
    "corinthians": [
        {"id": "socrates_cor", "name": "Sócrates", "position": "MEI", "team": "Corinthians", "era": "80s", "icon": "🧠", "rating": 92},
        {"id": "ze_maria", "name": "Zé Maria", "position": "LD", "team": "Corinthians", "era": "80s", "icon": "🏃", "rating": 81},
        {"id": "wladimir", "name": "Wladimir", "position": "LE", "team": "Corinthians", "era": "80s", "icon": "🛡️", "rating": 80},
        {"id": "casagrande", "name": "Casagrande", "position": "ATA", "team": "Corinthians", "era": "80s", "icon": "🔥", "rating": 85},
        {"id": "cassio", "name": "Cássio", "position": "GOL", "team": "Corinthians", "era": "10s", "icon": "🧤", "rating": 86},
        {"id": "fagner", "name": "Fagner", "position": "LD", "team": "Corinthians", "era": "10s", "icon": "🏃", "rating": 83},
        {"id": "renato_augusto", "name": "Renato Augusto", "position": "MEI", "team": "Corinthians", "era": "10s", "icon": "⚡", "rating": 88},
        {"id": "paulinho", "name": "Paulinho", "position": "VOL", "team": "Corinthians", "era": "10s", "icon": "💪", "rating": 85},
    ],
    "botafogo": [
        {"id": "garrincha_bot", "name": "Garrincha", "position": "ATA", "team": "Botafogo", "era": "60s", "icon": "🦅", "rating": 96},
        {"id": "nilton_santos", "name": "Nilton Santos", "position": "LE", "team": "Botafogo", "era": "60s", "icon": "🛡️", "rating": 89},
        {"id": "zagallo", "name": "Zagallo", "position": "ATA", "team": "Botafogo", "era": "60s", "icon": "⚡", "rating": 85},
        {"id": "didi", "name": "Didí", "position": "VOL", "team": "Botafogo", "era": "60s", "icon": "🎯", "rating": 90},
        {"id": "jairzinho", "name": "Jairzinho", "position": "ATA", "team": "Botafogo", "era": "70s", "icon": "🔥", "rating": 86},
    ],
    "vasco": [
        {"id": "romario_vas", "name": "Romário", "position": "ATA", "team": "Vasco", "era": "90s", "icon": "🐆", "rating": 95},
        {"id": "edmundo_vas", "name": "Edmundo", "position": "ATA", "team": "Vasco", "era": "90s", "icon": "🔥", "rating": 87},
        {"id": "juninho_pe", "name": "Juninho Pernambucano", "position": "MEI", "team": "Vasco", "era": "00s", "icon": "🎯", "rating": 89},
        {"id": "bebeto", "name": "Bebeto", "position": "ATA", "team": "Vasco", "era": "90s", "icon": "🎯", "rating": 88},
        {"id": "claudio_taffarel", "name": "Cláudio Taffarel", "position": "GOL", "team": "Vasco", "era": "90s", "icon": "🧤", "rating": 87},
    ],
    "cruzeiro": [
        {"id": "ronaldo_cru", "name": "Ronaldo Fenômeno", "position": "ATA", "team": "Cruzeiro", "era": "90s", "icon": "🔥", "rating": 97},
        {"id": "tostao", "name": "Tostão", "position": "MEI", "team": "Cruzeiro", "era": "70s", "icon": "🧠", "rating": 89},
        {"id": "fabio_cru", "name": "Fábio", "position": "GOL", "team": "Cruzeiro", "era": "10s", "icon": "🧤", "rating": 85},
        {"id": "dede_cru", "name": "Dedé", "position": "ZAG", "team": "Cruzeiro", "era": "10s", "icon": "🏰", "rating": 86},
        {"id": "thiago_neves", "name": "Thiago Neves", "position": "MEI", "team": "Cruzeiro", "era": "10s", "icon": "⚡", "rating": 84},
    ],
    "sao_paulo": [
        {"id": "cafu_sp", "name": "Cafu", "position": "LD", "team": "São Paulo", "era": "90s", "icon": "🏃", "rating": 88},
        {"id": "rai", "name": "Rai", "position": "MEI", "team": "São Paulo", "era": "90s", "icon": "⚡", "rating": 87},
        {"id": "rogerio_ceni", "name": "Rogério Ceni", "position": "GOL", "team": "São Paulo", "era": "00s", "icon": "👑", "rating": 92},
        {"id": "kaka", "name": "Kaká", "position": "MEI", "team": "São Paulo", "era": "00s", "icon": "✨", "rating": 90},
        {"id": "lucas_moura", "name": "Lucas Moura", "position": "ATA", "team": "São Paulo", "era": "10s", "icon": "⚡", "rating": 87},
    ],
    "internacional": [
        {"id": "falcao_int", "name": "Paulo Roberto Falcão", "position": "VOL", "team": "Internacional", "era": "80s", "icon": "🎯", "rating": 91},
        {"id": "dunga", "name": "Dunga", "position": "VOL", "team": "Internacional", "era": "90s", "icon": "💪", "rating": 86},
        {"id": "fernandao", "name": "Fernandão", "position": "ATA", "team": "Internacional", "era": "00s", "icon": "👑", "rating": 88},
    ],
    "gremio": [
        {"id": "renato_gaucho", "name": "Renato Gaúcho", "position": "ATA", "team": "Grêmio", "era": "90s", "icon": "🔥", "rating": 85},
        {"id": "jardel", "name": "Jardel", "position": "ATA", "team": "Grêmio", "era": "90s", "icon": "🎯", "rating": 88},
        {"id": "lucas_leiva", "name": "Lucas Leiva", "position": "VOL", "team": "Grêmio", "era": "00s", "icon": "💪", "rating": 86},
        {"id": "pedro_geromel", "name": "Pedro Geromel", "position": "ZAG", "team": "Grêmio", "era": "10s", "icon": "🏰", "rating": 88},
    ],
    "selecao_1970": [
        {"id": "pele_sel", "name": "Pelé (1970)", "position": "ATA", "team": "Seleção 1970", "era": "70s", "icon": "👑", "rating": 99},
        {"id": "jairzinho_sel", "name": "Jairzinho (1970)", "position": "ATA", "team": "Seleção 1970", "era": "70s", "icon": "🔥", "rating": 88},
        {"id": "tostao_sel", "name": "Tostão (1970)", "position": "MEI", "team": "Seleção 1970", "era": "70s", "icon": "🧠", "rating": 89},
    ],
    "selecao_1982": [
        {"id": "zico_sel", "name": "Zico (1982)", "position": "MEI", "team": "Seleção 1982", "era": "80s", "icon": "⚡", "rating": 97},
        {"id": "socrates_sel", "name": "Sócrates (1982)", "position": "MEI", "team": "Seleção 1982", "era": "80s", "icon": "🧠", "rating": 92},
        {"id": "falcao_sel", "name": "Falcão (1982)", "position": "VOL", "team": "Seleção 1982", "era": "80s", "icon": "🎯", "rating": 91},
    ],
    "selecao_1994": [
        {"id": "romario_sel", "name": "Romário (1994)", "position": "ATA", "team": "Seleção 1994", "era": "90s", "icon": "🐆", "rating": 95},
        {"id": "bebeto_sel", "name": "Bebeto (1994)", "position": "ATA", "team": "Seleção 1994", "era": "90s", "icon": "🎯", "rating": 88},
        {"id": "cafu_sel", "name": "Cafu (1994)", "position": "LD", "team": "Seleção 1994", "era": "90s", "icon": "🏃", "rating": 88},
    ],
    "selecao_2002": [
        {"id": "ronaldo_sel", "name": "Ronaldo (2002)", "position": "ATA", "team": "Seleção 2002", "era": "00s", "icon": "🔥", "rating": 97},
        {"id": "rivaldo_sel", "name": "Rivaldo (2002)", "position": "MEI", "team": "Seleção 2002", "era": "00s", "icon": "⚡", "rating": 90},
        {"id": "roberto_carlos", "name": "Roberto Carlos", "position": "LE", "team": "Seleção 2002", "era": "00s", "icon": "🚀", "rating": 88},
        {"id": "ronaldinho_gaucho", "name": "Ronaldinho Gaúcho", "position": "MEI", "team": "Seleção 2002", "era": "00s", "icon": "✨", "rating": 94},
    ],
}

# ===== VARIÁVEIS GLOBAIS =====
active_games = {}

# ===== FUNÇÕES =====
def generate_draft_pool():
    """Gera 6 times aleatórios com seus jogadores"""
    available_teams = list(PLAYERS_DB.keys())
    selected_teams = random.sample(available_teams, min(6, len(available_teams)))
    
    pool = []
    for team in selected_teams:
        players = PLAYERS_DB[team].copy()
        random.shuffle(players)
        pool.append({
            "team_name": team.replace('_', ' ').title(),
            "players": players[:8],
            "era": players[0].get("era", "Histórico") if players else "Histórico"
        })
    return pool

def calculate_chemistry(team):
    if not team:
        return 0
    total = 50
    eras = {}
    teams = {}
    for player in team:
        era = player.get("era", "90s")
        eras[era] = eras.get(era, 0) + 1
        team_name = player.get("team", "")
        if team_name:
            teams[team_name] = teams.get(team_name, 0) + 1
    for count in eras.values():
        if count >= 2:
            total += 5 * (count - 1)
    for count in teams.values():
        if count >= 2:
            total += 8 * (count - 1)
    return min(100, max(0, total))

def calculate_team_strength(team):
    """Calcula a força do time baseado nos atributos"""
    if not team or len(team) < 11:
        return 0
    total = 0
    for player in team:
        if 'attributes' in player:
            attrs = player['attributes']
            strength = (
                attrs.get('finishing', 50) * 0.25 +
                attrs.get('passing', 50) * 0.20 +
                attrs.get('defense', 50) * 0.20 +
                attrs.get('physical', 50) * 0.15 +
                attrs.get('speed', 50) * 0.15 +
                attrs.get('heading', 50) * 0.05
            )
            total += strength
        else:
            total += player.get('rating', 75) * 0.8
    return total / max(1, len(team))

def simulate_match(team1, team2, match_type="groups"):
    """Simula uma partida entre dois times"""
    strength1 = calculate_team_strength(team1)
    strength2 = calculate_team_strength(team2)
    
    random_factor1 = random.uniform(0.7, 1.3)
    random_factor2 = random.uniform(0.7, 1.3)
    
    final_strength1 = strength1 * random_factor1
    final_strength2 = strength2 * random_factor2
    
    goals1 = max(0, int(final_strength1 / 15 + random.uniform(-0.5, 1.5)))
    goals2 = max(0, int(final_strength2 / 15 + random.uniform(-0.5, 1.5)))
    
    if goals1 == 0 and goals2 == 0:
        if random.random() < 0.5:
            goals1 = 1
        else:
            goals2 = 1
    
    events = []
    for _ in range(goals1):
        minute = random.randint(15, 90)
        scorer = random.choice(team1) if team1 else {"name": "Jogador"}
        events.append({"minute": minute, "team": "home", "player": scorer.get("name", "Jogador"), "type": "goal"})
    
    for _ in range(goals2):
        minute = random.randint(15, 90)
        scorer = random.choice(team2) if team2 else {"name": "Jogador"}
        events.append({"minute": minute, "team": "away", "player": scorer.get("name", "Jogador"), "type": "goal"})
    
    events.sort(key=lambda x: x["minute"])
    
    return {
        "home_goals": goals1,
        "away_goals": goals2,
        "events": events,
        "home_strength": round(strength1, 1),
        "away_strength": round(strength2, 1),
        "winner": "home" if goals1 > goals2 else "away" if goals2 > goals1 else "draw"
    }

def generate_opponent_team(game, index):
    """Gera um time adversário para o torneio"""
    opponent = []
    all_players = []
    for team in game['draft_pool']:
        all_players.extend(team['players'])
    
    positions = ['GOL', 'LD', 'ZAG', 'ZAG', 'LE', 'VOL', 'MC', 'MEI', 'ATA', 'ATA', 'ATA']
    names = ['Adversário', 'Oponente', 'Desafiante', 'Rival', 'Competidor']
    
    while len(opponent) < 11:
        if all_players:
            player = random.choice(all_players)
            opponent.append(player.copy())
            all_players.remove(player)
        else:
            pos = positions[len(opponent) % len(positions)]
            opponent.append({
                "id": f"gen_{len(opponent)}",
                "name": f"{random.choice(names)} {len(opponent) + 1}",
                "position": pos,
                "team": f"Time {index + 1}",
                "era": "00s",
                "icon": "⚽",
                "rating": random.randint(60, 85),
                "attributes": {
                    "finishing": random.randint(50, 85),
                    "passing": random.randint(50, 85),
                    "defense": random.randint(50, 85),
                    "physical": random.randint(50, 85),
                    "heading": random.randint(50, 85),
                    "speed": random.randint(50, 85)
                }
            })
    
    return opponent

def create_tournament_structure(game):
    """Cria a estrutura do torneio: grupos + mata-mata"""
    opponents = []
    for i in range(7):
        opponents.append({
            "id": f"opp_{i}",
            "name": f"Time {i + 1}",
            "team": generate_opponent_team(game, i),
            "points": 0,
            "goals_for": 0,
            "goals_against": 0
        })
    
    my_team = {
        "id": "my_team",
        "name": "Meu Time",
        "team": game['my_team'],
        "points": 0,
        "goals_for": 0,
        "goals_against": 0
    }
    
    all_teams = [my_team] + opponents
    random.shuffle(all_teams)
    
    group_a = all_teams[:4]
    group_b = all_teams[4:]
    
    return {
        "group_a": group_a,
        "group_b": group_b,
        "matches": [],
        "semifinal_results": [],
        "final": None,
        "status": "groups",
        "champion": None
    }

# ===== ROTAS =====
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/new_game', methods=['POST'])
def new_game():
    """Cria uma nova partida com torneio"""
    game_id = str(uuid.uuid4())[:8]
    draft_pool = generate_draft_pool()
    
    game_data = {
        "id": game_id,
        "draft_pool": draft_pool,
        "my_team": [],
        "available_trades": 3,
        "chemistry": 0,
        "status": "draft",
        "tournament": None,
        "tournament_phase": "draft"
    }
    
    active_games[game_id] = game_data
    return jsonify({
        "game_id": game_id,
        "draft_pool": draft_pool
    })

@app.route('/api/draft_pick', methods=['POST'])
def draft_pick():
    """Escolhe um jogador"""
    data = request.json
    game_id = data.get('game_id')
    player_id = data.get('player_id')
    team_name = data.get('team_name')
    
    if game_id not in active_games:
        return jsonify({"error": "Partida não encontrada"}), 404
    
    game = active_games[game_id]
    if len(game['my_team']) >= 11:
        return jsonify({"error": "Time já está completo!"}), 400
    
    player_to_add = None
    for team in game['draft_pool']:
        if team['team_name'].lower() == team_name.lower():
            for player in team['players']:
                if player['id'] == player_id:
                    player_to_add = player.copy()
                    team['players'].remove(player)
                    break
            if player_to_add:
                break
    
    if player_to_add:
        game['my_team'].append(player_to_add)
        game['chemistry'] = calculate_chemistry(game['my_team'])
        
        if len(game['my_team']) >= 11:
            game['tournament'] = create_tournament_structure(game)
            game['tournament_phase'] = "groups"
        
        return jsonify({
            "team": game['my_team'],
            "chemistry": game['chemistry'],
            "available_trades": game['available_trades']
        })
    
    return jsonify({"error": "Jogador não encontrado"}), 404

@app.route('/api/trade_player', methods=['POST'])
def trade_player():
    """Troca um jogador do time"""
    data = request.json
    game_id = data.get('game_id')
    player_id = data.get('player_id')
    
    if game_id not in active_games:
        return jsonify({"error": "Partida não encontrada"}), 404
    
    game = active_games[game_id]
    
    if game['available_trades'] <= 0:
        return jsonify({"error": "Sem trocas disponíveis"}), 400
    
    # Remove jogador do time
    player_removed = None
    for i, player in enumerate(game['my_team']):
        if player['id'] == player_id:
            player_removed = game['my_team'].pop(i)
            break
    
    if not player_removed:
        return jsonify({"error": "Jogador não encontrado no time"}), 404
    
    # Adiciona um jogador substituto
    new_player = None
    for team in game['draft_pool']:
        if team['players']:
            new_player = team['players'].pop(0)
            break
    
    if new_player:
        game['my_team'].append(new_player)
        game['available_trades'] -= 1
        game['chemistry'] = calculate_chemistry(game['my_team'])
        
        return jsonify({
            "team": game['my_team'],
            "chemistry": game['chemistry'],
            "available_trades": game['available_trades']
        })
    else:
        game['my_team'].append(player_removed)
        return jsonify({"error": "Não há jogadores disponíveis para troca"}), 400

@app.route('/api/roll_dice', methods=['POST'])
def roll_dice():
    data = request.json
    game_id = data.get('game_id')
    team_name = data.get('team_name')
    
    if game_id not in active_games:
        return jsonify({"error": "Partida não encontrada"}), 404
    
    game = active_games[game_id]
    for team in game['draft_pool']:
        if team['team_name'].lower() == team_name.lower():
            if team['players']:
                player = random.choice(team['players'])
                return jsonify({"player": player, "team_name": team['team_name']})
            else:
                return jsonify({"error": "Sem jogadores"}), 400
    
    return jsonify({"error": "Time não encontrado"}), 404

@app.route('/api/simulate_group_match', methods=['POST'])
def simulate_group_match():
    """Simula uma partida da fase de grupos"""
    data = request.json
    game_id = data.get('game_id')
    
    if game_id not in active_games:
        return jsonify({"error": "Partida não encontrada"}), 404
    
    game = active_games[game_id]
    tournament = game.get('tournament')
    
    if not tournament:
        return jsonify({"error": "Torneio não iniciado"}), 400
    
    if tournament['status'] != 'groups':
        return jsonify({"error": "Fase de grupos já concluída"}), 400
    
    all_teams = tournament['group_a'] + tournament['group_b']
    
    my_team_data = None
    for team in all_teams:
        if team['id'] == 'my_team':
            my_team_data = team
            break
    
    if not my_team_data:
        return jsonify({"error": "Time do jogador não encontrado"}), 404
    
    played_opponents = [m['away_id'] for m in tournament.get('matches', []) if m.get('home_id') == 'my_team']
    available_opponents = [t for t in all_teams if t['id'] != 'my_team' and t['id'] not in played_opponents]
    
    if not available_opponents:
        tournament['status'] = 'semifinals'
        return jsonify({
            "phase": "semifinals",
            "message": "Fase de grupos concluída! Iniciando mata-mata..."
        })
    
    opponent = random.choice(available_opponents)
    match_result = simulate_match(my_team_data['team'], opponent['team'])
    
    my_team_data['goals_for'] += match_result['home_goals']
    my_team_data['goals_against'] += match_result['away_goals']
    opponent['goals_for'] += match_result['away_goals']
    opponent['goals_against'] += match_result['home_goals']
    
    if match_result['home_goals'] > match_result['away_goals']:
        my_team_data['points'] += 3
    elif match_result['home_goals'] == match_result['away_goals']:
        my_team_data['points'] += 1
        opponent['points'] += 1
    else:
        opponent['points'] += 3
    
    match_record = {
        "home_id": 'my_team',
        "home_name": "Meu Time",
        "home_goals": match_result['home_goals'],
        "away_id": opponent['id'],
        "away_name": opponent['name'],
        "away_goals": match_result['away_goals'],
        "events": match_result['events'],
        "phase": "groups"
    }
    
    if 'matches' not in tournament:
        tournament['matches'] = []
    tournament['matches'].append(match_record)
    
    return jsonify({
        "match": match_record,
        "my_team_stats": {
            "points": my_team_data['points'],
            "goals_for": my_team_data['goals_for'],
            "goals_against": my_team_data['goals_against']
        },
        "remaining_matches": len(available_opponents) - 1,
        "phase": "groups"
    })

@app.route('/api/simulate_semifinal', methods=['POST'])
def simulate_semifinal():
    """Simula uma partida da semifinal"""
    data = request.json
    game_id = data.get('game_id')
    
    if game_id not in active_games:
        return jsonify({"error": "Partida não encontrada"}), 404
    
    game = active_games[game_id]
    tournament = game.get('tournament')
    
    if not tournament:
        return jsonify({"error": "Torneio não iniciado"}), 400
    
    if tournament['status'] != 'semifinals':
        return jsonify({"error": "Semifinais não disponíveis"}), 400
    
    all_teams = tournament['group_a'] + tournament['group_b']
    sorted_teams = sorted(all_teams, key=lambda x: (-x['points'], -x['goals_for'], x['goals_against']))
    
    if 'semifinalists' not in tournament:
        tournament['semifinalists'] = sorted_teams[:4]
        tournament['semifinal_matches'] = [
            {"home": tournament['semifinalists'][0], "away": tournament['semifinalists'][3]},
            {"home": tournament['semifinalists'][1], "away": tournament['semifinalists'][2]}
        ]
        tournament['semifinal_results'] = []
    
    remaining = [m for m in tournament['semifinal_matches'] if m not in tournament.get('semifinal_results', [])]
    
    if not remaining:
        tournament['status'] = 'final'
        return jsonify({"phase": "final", "message": "Semifinais concluídas! Hora da final!"})
    
    match = remaining[0]
    result = simulate_match(match['home']['team'], match['away']['team'])
    
    match_record = {
        "home_name": match['home']['name'],
        "home_goals": result['home_goals'],
        "away_name": match['away']['name'],
        "away_goals": result['away_goals'],
        "winner": match['home']['name'] if result['home_goals'] > result['away_goals'] else match['away']['name'],
        "events": result['events'],
        "phase": "semifinal"
    }
    
    if 'semifinal_results' not in tournament:
        tournament['semifinal_results'] = []
    tournament['semifinal_results'].append(match_record)
    
    if len(tournament['semifinal_results']) >= 2:
        tournament['status'] = 'final'
        finalists = [
            tournament['semifinal_results'][0]['winner'],
            tournament['semifinal_results'][1]['winner']
        ]
        tournament['final'] = {
            "home": finalists[0],
            "away": finalists[1],
            "played": False
        }
        return jsonify({
            "phase": "final",
            "message": "Semifinais concluídas! Hora da final!",
            "finalists": finalists
        })
    
    return jsonify({
        "match": match_record,
        "phase": "semifinal",
        "remaining": len(remaining) - 1
    })

@app.route('/api/simulate_final', methods=['POST'])
def simulate_final():
    """Simula a final do torneio"""
    data = request.json
    game_id = data.get('game_id')
    
    if game_id not in active_games:
        return jsonify({"error": "Partida não encontrada"}), 404
    
    game = active_games[game_id]
    tournament = game.get('tournament')
    
    if not tournament:
        return jsonify({"error": "Torneio não iniciado"}), 400
    
    if tournament['status'] != 'final':
        return jsonify({"error": "Final não disponível"}), 400
    
    if tournament['final']['played']:
        return jsonify({"error": "Final já foi jogada"}), 400
    
    all_teams = tournament['group_a'] + tournament['group_b']
    home_team = None
    away_team = None
    
    for team in all_teams:
        if team['name'] == tournament['final']['home']:
            home_team = team
        if team['name'] == tournament['final']['away']:
            away_team = team
    
    if not home_team or not away_team:
        return jsonify({"error": "Times da final não encontrados"}), 404
    
    result = simulate_match(home_team['team'], away_team['team'], "final")
    
    match_record = {
        "home_name": home_team['name'],
        "home_goals": result['home_goals'],
        "away_name": away_team['name'],
        "away_goals": result['away_goals'],
        "winner": home_team['name'] if result['home_goals'] > result['away_goals'] else away_team['name'],
        "events": result['events'],
        "phase": "final"
    }
    
    tournament['final']['played'] = True
    tournament['final']['result'] = match_record
    tournament['status'] = 'finished'
    tournament['champion'] = match_record['winner']
    
    return jsonify({
        "match": match_record,
        "champion": match_record['winner'],
        "phase": "finished"
    })

@app.route('/api/tournament_status', methods=['POST'])
def tournament_status():
    """Retorna o status atual do torneio"""
    data = request.json
    game_id = data.get('game_id')
    
    if game_id not in active_games:
        return jsonify({"error": "Partida não encontrada"}), 404
    
    game = active_games[game_id]
    tournament = game.get('tournament')
    
    if not tournament:
        return jsonify({"status": "draft"})
    
    return jsonify({
        "status": tournament['status'],
        "group_a": tournament.get('group_a', []),
        "group_b": tournament.get('group_b', []),
        "matches": tournament.get('matches', []),
        "semifinal_results": tournament.get('semifinal_results', []),
        "final": tournament.get('final', {}),
        "champion": tournament.get('champion', None)
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
    