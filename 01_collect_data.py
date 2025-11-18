# collect_data.py - COLLECTE DONNÉES MARCHÉ AVEC DEBUG
import yfinance as yf
import feedparser
import json
from datetime import datetime
import os
import traceback

def check_dependencies():
    """Vérifie si les dépendances sont installées"""
    print("🔍 Vérification des dépendances...")
    required_modules = ['yfinance', 'feedparser', 'pandas']
    missing = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"   ✅ {module}")
        except ImportError as e:
            missing.append(module)
            print(f"   ❌ {module}: {e}")
    
    if missing:
        print(f"\n❌ Modules manquants: {', '.join(missing)}")
        print("📦 Installation avec: pip install " + " ".join(missing))
        return False
    return True


def collect_market_data():
    """Collecte données marché avec gestion d'erreurs et multiple timeframes"""
    symbols = {
        '^DJI': 'Dow Jones',
        '^GSPC': 'S&P 500', 
        'EURUSD=X': 'EUR/USD',
        'GC=F': 'Gold'
    }
    
    data = {}
    print("📈 Collecte des données marché (multi-timeframes)...")
    
    for symbol, name in symbols.items():
        try:
            ticker = yf.Ticker(symbol)
            
            # Récupération des données
            hist_5d = ticker.history(period='5d')
            hist_60d = ticker.history(period='60d', interval='1d')
            hist_1y = ticker.history(period='1y', interval='1d')
            info = ticker.info
            
            current_price = hist_5d['Close'].iloc[-1]
            
            data[symbol] = {
                'name': name,
                'current_price': float(current_price),
                'change_percent': float(info.get('regularMarketChangePercent', 0)),
                'volume': int(info.get('regularMarketVolume', 0)),
                'high_52w': float(info.get('fiftyTwoWeekHigh', 0)),
                'low_52w': float(info.get('fiftyTwoWeekLow', 0)),
                
                # DONNÉES 60 JOURS (analyse technique) - METHODES MODERNES
                'last_60_days': {
                    'dates': hist_60d.index.strftime('%Y-%m-%d').tolist(),
                    'open': hist_60d['Open'].ffill().tolist(),
                    'high': hist_60d['High'].ffill().tolist(),
                    'low': hist_60d['Low'].ffill().tolist(),
                    'close': hist_60d['Close'].ffill().tolist(),
                    'volume': hist_60d['Volume'].fillna(0).tolist()
                },
                
                # DONNÉES 1 AN (contexte long terme)
                'last_1_year': {
                    'dates': hist_1y.index.strftime('%Y-%m-%d').tolist(),
                    'close': hist_1y['Close'].ffill().tolist(),
                    'high': hist_1y['High'].ffill().tolist(),
                    'low': hist_1y['Low'].ffill().tolist()
                },
                
                # EXISTANT - 5 derniers jours détaillés
                'last_5_days': {
                    'dates': hist_5d.index.strftime('%Y-%m-%d').tolist(),
                    'open': hist_5d['Open'].tolist(),
                    'high': hist_5d['High'].tolist(),
                    'low': hist_5d['Low'].tolist(),
                    'close': hist_5d['Close'].tolist(),
                    'volume': hist_5d['Volume'].tolist()
                }
            }
            print(f"✅ {name}: ${current_price:.2f}")
            
        except Exception as e:
            print(f"❌ Erreur {symbol}: {e}")
            data[symbol] = {'error': str(e)}
    
    return data


def collect_news_feeds():
    """Collecte actualités"""
    print("📰 Début collect_news_feeds()")
    
    feeds = [
        'https://feeds.bloomberg.com/markets/news.rss',
        'https://www.reuters.com/rssFeed/businessNews',
    ]
    
    articles = []
    
    for feed_url in feeds:
        try:
            print(f"  🔄 Parsing RSS: {feed_url}")
            feed = feedparser.parse(feed_url)
            print(f"     ✅ {len(feed.entries)} articles trouvés")
            
            for entry in feed.entries[:3]:  # Limité à 3 pour test
                article_data = {
                    'title': entry.get('title', 'N/A'),
                    'summary': entry.get('summary', entry.get('description', ''))[:200],
                    'published': entry.get('published', datetime.now().isoformat()),
                    'link': entry.get('link', '')
                }
                articles.append(article_data)
                print(f"     📰 {entry.get('title', '')[:50]}...")
                
        except Exception as e:
            print(f"⚠️  Erreur RSS {feed_url}: {e}")
    
    print(f"📰 FIN collect_news_feeds() - {len(articles)} articles")
    return articles

def main():
    """Script principal avec debug complet"""
    print("=" * 60)
    print("🚀 DÉMARRAGE COLLECTE DONNÉES AVEC DEBUG")
    print("=" * 60)
    
    try:
        # Vérifier les dépendances d'abord
        if not check_dependencies():
            print("\n❌ Dépendances manquantes - ARRÊT")
            return
        
        os.makedirs('data', exist_ok=True)
        print("✅ Dossier data créé/vérifié")
        
        print("\n" + "=" * 40)
        print("📊 PHASE 1: DONNÉES MARCHÉ")
        print("=" * 40)
        market_data = collect_market_data()
        
        print("\n" + "=" * 40)
        print("📰 PHASE 2: ACTUALITÉS")
        print("=" * 40)
        news_data = collect_news_feeds()
        
        timestamp = datetime.now().isoformat()
        
        # Sauvegarde des données
        with open('data/market_data.json', 'w', encoding='utf-8') as f:
            json.dump(market_data, f, indent=2, ensure_ascii=False)
        print("✅ market_data.json sauvegardé")
        
        with open('data/news_feeds.json', 'w', encoding='utf-8') as f:
            json.dump(news_data, f, indent=2, ensure_ascii=False)
        print("✅ news_feeds.json sauvegardé")
        
        print(f"\n🎉 COLLECTE TERMINÉE : {timestamp}")
        print(f"📁 Données sauvegardées dans: data/market_data.json")
        
        # Résumé
        print(f"\n📊 RÉSUMÉ COLLECTE:")
        for symbol, data in market_data.items():
            if 'error' not in data:
                print(f"   ✅ {data['name']}: ${data['current_price']:.2f}")
            else:
                print(f"   ❌ {symbol}: ERREUR")
        
    except Exception as e:
        print(f"\n💥 ERREUR CRITIQUE dans main(): {e}")
        print(f"🔍 Stack trace: {traceback.format_exc()}")

if __name__ == "__main__":
    main()
    print("\n🏁 Script terminé.")