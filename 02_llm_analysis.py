# llm_analysis.py - GÉNÉRATION DU PROMPT POUR CHAT
import json
import os
from datetime import datetime

def load_data():
    """Charge les données collectées"""
    with open('data/market_data.json', 'r', encoding='utf-8') as f:
        market_data = json.load(f)
    with open('data/news_feeds.json', 'r', encoding='utf-8') as f:
        news_data = json.load(f)
    return market_data, news_data

def create_analysis_prompt(market_data, news_data):
    """Crée un prompt formaté pour l'analyse via chat"""
    
    # Formatage des données marché pour une meilleure lisibilité
    market_summary = "📊 DONNÉES MARCHÉ ACTUELLES:\n\n"
    for symbol, data in market_data.items():
        if 'error' not in data:
            market_summary += f"🔹 {data['name']} ({symbol}):\n"
            market_summary += f"   • Prix: ${data['current_price']:.2f}\n"
            market_summary += f"   • Variation: {data['change_percent']:.2f}%\n"
            market_summary += f"   • Volume: {data['volume']:,}\n"
            market_summary += f"   • 52 semaines: ${data['low_52w']:.2f} - ${data['high_52w']:.2f}\n\n"
    
    # Formatage des actualités
    news_summary = "📰 ACTUALITÉS FINANCIÈRES RÉCENTES:\n\n"
    for i, article in enumerate(news_data[:10], 1):
        news_summary += f"{i}. {article['title']}\n"
        news_summary += f"   📝 {article['summary'][:200]}...\n"
        news_summary += f"   🔗 {article['link']}\n\n"
    
    prompt = f"""Tu es un expert en trading de dérivés avec 15 ans d'expérience. Analyse ces données marché et fournis des recommandations de trading précises.

{market_summary}

{news_summary}

📋 TÂCHES D'ANALYSE REQUISES:

1. ANALYSE TECHNIQUE pour chaque actif:
   - Identification de la tendance (Haussière/Baissière/Sideways)
   - Niveaux de support et résistance clés
   - Signaux techniques (RSI, MACD, Moyennes mobiles)

2. IMPACT DES ACTUALITÉS:
   - Comment les news affectent chaque marché
   - Sentiment général du marché
   - Risques géopolitiques ou économiques

3. RECOMMANDATIONS TRADING pour chaque actif:
   - Signal: ACHAT / VENTE / NEUTRE
   - Niveau d'entrée précis
   - Stop-loss de protection
   - Take-profit cible
   - Score de confiance (1-10)

4. ANALYSE DES RISQUES:
   - Facteurs de risque principaux
   - Volatilité attendue
   - Horizon temporel recommandé

⚠️ FORMAT DE RÉPONSE EXIGÉ (JSON uniquement):

{{
  "analysis_timestamp": "2024-01-15 14:30:00",
  "market_overview": "Résumé concis du contexte de marché",
  "assets_analysis": {{
    "^DJI": {{
      "current_trend": "HAUSSIER/BAISSIER/SIDEWAYS",
      "technical_signals": ["Signal1", "Signal2"],
      "news_impact": "Impact spécifique des actualités",
      "trading_signal": "ACHAT/VENTE/NEUTRE",
      "confidence_score": 8,
      "entry_price": 35000.50,
      "stop_loss": 34800.00,
      "take_profit": 35500.00,
      "reasoning": "Justification détaillée basée sur technique et fondamentaux"
    }},
    "^GSPC": {{...}},
    "EURUSD=X": {{...}},
    "GC=F": {{...}}
  }},
  "key_risk_factors": ["Risque1", "Risque2", "Risque3"],
  "overall_sentiment": "OPTIMISTE/PRUDENT/RISK_OFF",
  "portfolio_recommendation": "Allocation recommandée entre les actifs"
}}

🎯 IMPORTANT: 
- Sois précis dans les niveaux de prix
- Justifie chaque recommandation
- Prends en compte le contexte macroéconomique
- Réponds UNIQUEMENT avec le JSON, sans texte supplémentaire"""

    return prompt

def save_prompt_to_file(prompt):
    """Sauvegarde le prompt dans un fichier texte"""
    os.makedirs('data', exist_ok=True)
    
    filename = f"data/llm_prompt_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(prompt)
    
    return filename

def main():
    print("🚀 Génération du prompt d'analyse...")
    
    try:
        # Charger les données
        market_data, news_data = load_data()
        
        # Créer le prompt
        prompt = create_analysis_prompt(market_data, news_data)
        
        # Sauvegarder le prompt
        filename = save_prompt_to_file(prompt)
        
        print(f"\n✅ Prompt généré avec succès!")
        print(f"📁 Fichier sauvegardé: {filename}")
        
        print("\n" + "=" * 80)
        print("📋 PROMPT PRÊT POUR LE CHAT (premières 2000 caractères):")
        print("=" * 80)
        print(prompt[:2000] + "..." if len(prompt) > 2000 else prompt)
        print(f"\n... (prompt complet dans le fichier: {filename})")
        
        print(f"\n💡 Instructions:")
        print(f"1. Copiez le contenu du fichier {filename}")
        print(f"2. Collez-le dans votre chat DeepSeek/Qwen/CoPilot/ChatGPT")
        print(f"3. Recevez l'analyse structurée en JSON")
        
    except FileNotFoundError as e:
        print(f"❌ Fichier de données manquant: {e}")
        print("➡️  Exécutez d'abord: python 01_collect_data.py")
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    main()