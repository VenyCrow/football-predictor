from flask import Flask, render_template, request, jsonify
import requests
from datetime import datetime, timedelta
import random
import statistics
from concurrent.futures import ThreadPoolExecutor
import os

app = Flask(__name__)

class UltimateFootballPredictor:
    def __init__(self):
        self.api_config = {
            'football_data': os.getenv('FOOTBALL_DATA_API_KEY', '9e31bf8af5414ba2a3c48d85b4c2a8c8'),
            'api_football': os.getenv('RAPIDAPI_KEY', '3c44741c2dmshe9fe3b1328b11a2p121323jsnc955c3b74d23')
        }
        print("🚀 UltimateFootballPredictor initialisé!")

    def get_football_data_matches(self, days=3):
        """Récupère les matchs de Football-Data.org"""
        matches = []
        try:
            url = "https://api.football-data.org/v4/matches"
            headers = {'X-Auth-Token': self.api_config['football_data']}
            
            date_from = datetime.now().strftime('%Y-%m-%d')
            date_to = (datetime.now() + timedelta(days=days)).strftime('%Y-%m-%d')
            
            params = {
                'dateFrom': date_from,
                'dateTo': date_to,
                'limit': 200
            }
            
            print("📥 Récupération Football-Data...")
            response = requests.get(url, headers=headers, params=params)
            
            if response.status_code == 200:
                data = response.json()
                for match in data.get('matches', []):
                    if 'homeTeam' in match and 'awayTeam' in match and 'name' in match['homeTeam']:
                        match_data = {
                            'id': match.get('id'),
                            'home_team': match['homeTeam']['name'],
                            'away_team': match['awayTeam']['name'],
                            'league': match['competition']['name'],
                            'date': match['utcDate'],
                            'formatted_date': self.format_date(match['utcDate']),
                            'source': 'football_data',
                            'predictions': self.calculate_advanced_predictions(
                                match['homeTeam']['name'], 
                                match['awayTeam']['name'], 
                                match['competition']['name']
                            )
                        }
                        matches.append(match_data)
                
                print(f"✅ {len(matches)} matchs depuis Football-Data")
            else:
                print(f"❌ Erreur Football-Data: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Erreur Football-Data: {e}")
        
        return matches

    def get_rapidapi_matches(self):
        """Récupère les matchs de RapidAPI"""
        matches = []
        try:
            url = "https://api-football-v1.p.rapidapi.com/v3/fixtures"
            headers = {
                'X-RapidAPI-Key': self.api_config['api_football'],
                'X-RapidAPI-Host': 'api-football-v1.p.rapidapi.com'
            }
            
            today = datetime.now().strftime('%Y-%m-%d')
            to_date = (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d')
            
            params = {
                'from': today,
                'to': to_date,
                'league': 78,  # Bundesliga
            }
            
            print("📥 Récupération RapidAPI...")
            response = requests.get(url, headers=headers, params=params)
            
            if response.status_code == 200:
                data = response.json()
                for fixture in data.get('response', []):
                    match_data = {
                        'id': fixture['fixture']['id'],
                        'home_team': fixture['teams']['home']['name'],
                        'away_team': fixture['teams']['away']['name'],
                        'league': fixture['league']['name'],
                        'date': fixture['fixture']['date'],
                        'formatted_date': self.format_date(fixture['fixture']['date']),
                        'source': 'api_football',
                        'predictions': self.calculate_advanced_predictions(
                            fixture['teams']['home']['name'],
                            fixture['teams']['away']['name'],
                            fixture['league']['name']
                        )
                    }
                    matches.append(match_data)
                
                print(f"✅ {len(matches)} matchs depuis RapidAPI")
                
        except Exception as e:
            print(f"❌ Erreur RapidAPI: {e}")
        
        return matches

    def format_date(self, date_string):
        """Formate la date en français"""
        try:
            if 'T' in date_string:
                date_obj = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
            else:
                date_obj = datetime.fromisoformat(date_string)
            
            jours = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']
            jour_semaine = jours[date_obj.weekday()]
            date_formattee = date_obj.strftime('%d/%m/%Y - %H:%M')
            
            return f"{jour_semaine} {date_formattee}"
        except:
            return "Date à confirmer"

    def calculate_advanced_predictions(self, home_team, away_team, league):
        """Calcule les prédictions avancées"""
        # Base de données des moyennes de buts
        league_stats = {
            'Bundesliga': 3.2, 'Eredivisie': 3.1, 'Premier League': 2.8, 'Serie A': 2.7,
            'La Liga': 2.5, 'Ligue 1': 2.6, 'Champions League': 2.9, 'Europa League': 2.8,
            'MLS': 3.0, 'Brasileirão': 2.4, 'Primeira Liga': 2.4
        }
        
        base_goals = 2.5
        for league_key, avg_goals in league_stats.items():
            if league_key.lower() in league.lower():
                base_goals = avg_goals
                break
        
        # Ajustements pour équipes offensives
        adjustments = 0.0
        offensive_teams = [
            'Bayern Munich', 'Borussia Dortmund', 'Manchester City', 'Liverpool',
            'PSG', 'Real Madrid', 'Barcelona', 'Ajax', 'Bayer Leverkusen',
            'Arsenal', 'Inter Milan', 'Napoli', 'Atalanta'
        ]
        
        if home_team in offensive_teams:
            adjustments += 0.4
        if away_team in offensive_teams:
            adjustments += 0.3
        
        # Style de ligue offensive
        if any(ligue in league for ligue in ['Bundesliga', 'Eredivisie', 'MLS']):
            adjustments += 0.3
        
        final_goals = base_goals + adjustments + random.uniform(-0.2, 0.3)
        final_goals = round(max(2.1, final_goals), 2)
        
        # Prédiction de victoire réaliste
        team_strengths = {
            'Manchester City': 95, 'Real Madrid': 94, 'Bayern Munich': 93, 'Liverpool': 92,
            'PSG': 91, 'Barcelona': 90, 'Arsenal': 89, 'Inter Milan': 88,
            'Borussia Dortmund': 85, 'AC Milan': 84, 'Atletico Madrid': 86, 'Juventus': 83
        }
        
        home_strength = team_strengths.get(home_team, 70)
        away_strength = team_strengths.get(away_team, 70)
        home_advantage = 15
        
        total_strength = home_strength + home_advantage + away_strength
        home_win_prob = ((home_strength + home_advantage) / total_strength) * 100
        away_win_prob = (away_strength / total_strength) * 100
        draw_prob = 100 - home_win_prob - away_win_prob
        
        # Normalisation
        total = home_win_prob + away_win_prob + draw_prob
        home_win_prob = round((home_win_prob / total) * 100, 1)
        away_win_prob = round((away_win_prob / total) * 100, 1)
        draw_prob = round((draw_prob / total) * 100, 1)
        
        # Détermination du résultat
        if home_win_prob >= away_win_prob and home_win_prob >= draw_prob:
            result = '1'
            win_prob = home_win_prob
        elif away_win_prob >= home_win_prob and away_win_prob >= draw_prob:
            result = '2'
            win_prob = away_win_prob
        else:
            result = 'N'
            win_prob = draw_prob
        
        # Score final prédit
        if result == '1':
            home_goals = max(1, round(final_goals * 0.6))
            away_goals = max(0, round(final_goals * 0.4))
        elif result == '2':
            home_goals = max(0, round(final_goals * 0.4))
            away_goals = max(1, round(final_goals * 0.6))
        else:
            home_goals = round(final_goals * 0.5)
            away_goals = round(final_goals * 0.5)
        
        return {
            'goals': final_goals,
            'win': {
                'result': result,
                'probability': win_prob,
                'home_win': home_win_prob,
                'draw': draw_prob,
                'away_win': away_win_prob
            },
            'final_score': f"{home_goals}-{away_goals}",
            'confidence': min(0.95, 0.7 + (win_prob - 50) / 100)
        }

    def get_all_matches(self):
        """Récupère tous les matchs des APIs - MÉTHODE CORRIGÉE"""
        all_matches = []
        
        print("🔍 Début de la collecte des matchs...")
        
        # Récupérer les matchs de Football-Data
        fd_matches = self.get_football_data_matches()
        all_matches.extend(fd_matches)
        
        # Récupérer les matchs de RapidAPI
        rapid_matches = self.get_rapidapi_matches()
        all_matches.extend(rapid_matches)
        
        # Éliminer les doublons
        unique_matches = []
        seen = set()
        for match in all_matches:
            match_id = f"{match['home_team']}_{match['away_team']}_{match['date'][:10]}"
            if match_id not in seen:
                seen.add(match_id)
                unique_matches.append(match)
        
        print(f"📊 Total matchs uniques: {len(unique_matches)}")
        return unique_matches

# Instance globale CORRECTEMENT initialisée
predictor = UltimateFootballPredictor()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/predictions')
def get_predictions():
    try:
        print("🔍 Démarrage de l'analyse...")
        
        # Utiliser l'instance globale CORRECTE
        all_matches = predictor.get_all_matches()
        
        # Prédictions +2.0 buts
        goals_matches = [m for m in all_matches if m['predictions']['goals'] >= 2.0]
        goals_matches.sort(key=lambda x: x['predictions']['goals'], reverse=True)
        top_goals = goals_matches[:50]  # Réduit pour les tests
        
        # Victoires probables
        win_matches = [m for m in all_matches if m['predictions']['win']['probability'] >= 60]
        win_matches.sort(key=lambda x: x['predictions']['win']['probability'], reverse=True)
        top_wins = win_matches[:30]
        
        # Statistiques
        stats = {
            'total_matches': len(all_matches),
            'goals_matches': len(goals_matches),
            'win_matches': len(win_matches),
            'high_prob_wins': len([m for m in all_matches if m['predictions']['win']['probability'] >= 70])
        }
        
        if top_goals:
            stats['avg_goals'] = round(statistics.mean(m['predictions']['goals'] for m in top_goals[:20]), 2)
            stats['high_scoring'] = len([m for m in top_goals if m['predictions']['goals'] > 3.0])
        
        return jsonify({
            'success': True,
            'goals_predictions': top_goals,
            'win_predictions': top_wins,
            'stats': stats,
            'last_update': datetime.now().strftime('%d/%m/%Y %H:%M')
        })
        
    except Exception as e:
        print(f"❌ Erreur dans get_predictions: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/health')
def health_check():
    return jsonify({
        'status': 'healthy', 
        'timestamp': datetime.now().isoformat(),
        'service': 'Ultimate Football Predictor'
    })

@app.route('/api/debug')
def debug_info():
    """Route pour debuguer"""
    return jsonify({
        'football_data_key_set': bool(os.getenv('FOOTBALL_DATA_API_KEY')),
        'rapidapi_key_set': bool(os.getenv('RAPIDAPI_KEY')),
        'environment': 'production'
    })

if __name__ == '__main__':
    print("🚀 Démarrage de l'application Flask...")
    app.run(host='0.0.0.0', port=5000, debug=False)
