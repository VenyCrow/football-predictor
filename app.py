from flask import Flask, render_template, request, jsonify
import requests
import json
from datetime import datetime, timedelta
import time
from concurrent.futures import ThreadPoolExecutor
import random
import statistics
from collections import defaultdict
import os

app = Flask(__name__)

class UltimateFootballPredictor:
    def __init__(self):
        # 🔥 IMPORTANT: Utiliser os.getenv() pour les variables d'environnement
        self.api_config = {
            'football_data': os.getenv('FOOTBALL_DATA_API_KEY', '9e31bf8af5414ba2a3c48d85b4c2a8c8'),
            'api_football': os.getenv('RAPIDAPI_KEY', '3c44741c2dmshe9fe3b1328b11a2p121323jsnc955c3b74d23')
        }
        print(f"🔑 Configuration chargée - Football-Data: {self.api_config['football_data'][:10]}...")
        print(f"🔑 Configuration chargée - RapidAPI: {self.api_config['api_football'][:10]}...")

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

    # ... (le reste du code reste identique)

# Instance globale
predictor = UltimateFootballPredictor()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/predictions')
def get_predictions():
    try:
        print("🔍 Démarrage de l'analyse...")
        
        all_matches = predictor.get_all_matches()
        
        # Prédictions +2.0 buts
        goals_matches = [m for m in all_matches if m['predictions']['goals'] >= 2.0]
        goals_matches.sort(key=lambda x: x['predictions']['goals'], reverse=True)
        top_100_goals = goals_matches[:100]
        
        # Victoires probables
        win_matches = [m for m in all_matches if m['predictions']['win']['probability'] >= 60]
        win_matches.sort(key=lambda x: x['predictions']['win']['probability'], reverse=True)
        
        # Statistiques
        stats = {
            'total_matches': len(all_matches),
            'goals_matches': len(goals_matches),
            'win_matches': len(win_matches),
            'high_prob_wins': len([m for m in all_matches if m['predictions']['win']['probability'] >= 70])
        }
        
        if top_100_goals:
            stats['avg_goals'] = round(statistics.mean(m['predictions']['goals'] for m in top_100_goals), 2)
            stats['high_scoring'] = len([m for m in top_100_goals if m['predictions']['goals'] > 3.0])
        
        return jsonify({
            'success': True,
            'goals_predictions': top_100_goals,
            'win_predictions': win_matches[:50],
            'stats': stats,
            'last_update': datetime.now().strftime('%d/%m/%Y %H:%M')
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/health')
def health_check():
    return jsonify({
        'status': 'healthy', 
        'timestamp': datetime.now().isoformat(),
        'environment': 'production'
    })

@app.route('/api/debug')
def debug_info():
    """Route pour debuguer les variables d'environnement"""
    return jsonify({
        'football_data_key_set': bool(os.getenv('FOOTBALL_DATA_API_KEY')),
        'rapidapi_key_set': bool(os.getenv('RAPIDAPI_KEY')),
        'football_data_key_length': len(os.getenv('FOOTBALL_DATA_API_KEY', '')) if os.getenv('FOOTBALL_DATA_API_KEY') else 0,
        'rapidapi_key_length': len(os.getenv('RAPIDAPI_KEY', '')) if os.getenv('RAPIDAPI_KEY') else 0
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
