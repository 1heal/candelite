# Candelite 0.1 📊

**Projet Analyse Quantitative Trading avec LLM**

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-FOSS%20KPL-green)
![Python](https://img.shields.io/badge/python-3.8%2B-yellow)

## 🎯 Description

Système d'analyse automatique des marchés financiers utilisant des LLM (Large Language Models) pour générer des recommandations de trading avancées.

**Workflow Automatisé** : Collecte données → Analyse LLM → Visualisation Dashboard

## 📋 Fonctionnalités

### 🔍 Collecte de Données Multi-Sources
- **Données Marché** : Prix, volumes, tendances via Yahoo Finance
- **Actualités** : Flux RSS Bloomberg, Reuters
- **Timeframes** : 5 jours, 60 jours, 1 an d'historique
- **Actifs Supportés** : Indices, Forex, Matières premières

### 🤖 Analyse LLM Intelligente
- Analyse technique automatique (RSI, MACD, Bollinger Bands)
- Sentiment de marché et recommandations trading
- Détection de patterns et signaux
- Gestion des risques intégrée

### 📊 Visualisation Avancée
- Dashboard HTML interactif complet
- Graphiques en chandeliers avec indicateurs
- Volume Profile et Market Profile
- Analyse Fibonacci et Heikin-Ashi
- Points et Figures

## 🚀 Installation

### Prérequis
- **Python 3.8+** 
- **VS Code** (recommandé pour l'environnement de développement)

### 📦 Dépendances Python

Ouvrez VS Code et dans le terminal intégré, exécutez :

```bash
# Installation des packages requis
pip install yfinance feedparser pandas plotly numpy ta

# Ou installation via le fichier requirements
pip install -r requirements.txt
```

### Structure des Dépendances

| Package | Version | Usage |
|---------|---------|--------|
| `yfinance` | ≥0.2.18 | Collecte données marché |
| `feedparser` | ≥6.0.10 | Flux RSS actualités |
| `pandas` | ≥2.0.0 | Manipulation données |
| `plotly` | ≥5.14.0 | Visualisations interactives |
| `numpy` | ≥1.24.0 | Calculs scientifiques |
| `ta` | ≥0.10.0 | Indicateurs techniques |

## 🔄 Workflow du Système

```mermaid
flowchart TD
    A[🌐 Sources de Données] --> B[📥 01_collect_data.py]
    
    subgraph Sources [Sources Externes]
        C[Yahoo Finance<br/>Prix & Volumes]
        D[Bloomberg RSS<br/>Actualités]
        E[Reuters RSS<br/>News Financières]
    end
    
    B --> F[💾 Stockage JSON]
    F --> G[🤖 02_llm_analysis.py]
    
    subgraph LLM [Analyse IA]
        H[DeepSeek/Qwen<br/>ChatGPT/CoPilot]
        I[📊 Analyse Technique]
        J[🎯 Recommandations]
        K[⚠️ Gestion Risques]
    end
    
    G --> L[📄 candaulyse.json]
    L --> M[📈 03_dashboard.py]
    
    subgraph Dashboard [Visualisation]
        N[🕯️ Graphiques Chandeliers]
        O[📊 Indicateurs Techniques]
        P[📈 Volume Profile]
        Q[📐 Fibonacci]
        R[⚫⚪ Points & Figures]
    end
    
    M --> S[🌐 Dashboard HTML Final]
```

## 🛠 Utilisation

### 1. Collecte des Données
```bash
python 01_collect_data.py
```
*Génère : `data/market_data.json`, `data/news_feeds.json`*

### 2. Génération du Prompt LLM
```bash
python 02_llm_analysis.py
```
*Génère : `data/llm_prompt_YYYYMMDD_HHMMSS.txt`*

### 3. Analyse avec LLM
1. Copiez le contenu du fichier prompt généré
2. Collez dans votre LLM préféré (DeepSeek, Qwen, ChatGPT, CoPilot)
3. Sauvegardez la réponse JSON dans `outputs/candaulyse.json`

### 4. Génération du Dashboard
```bash
python 03_dashboard.py
```
*Génère : `outputs/YYYYMMDD_HHMMSS_DASHBOARD_FINAL.html`*

## 📁 Structure du Projet

```
candelite/
├── 01_collect_data.py          # Collecte données marché
├── 02_llm_analysis.py          # Génération prompts LLM
├── 03_dashboard.py            # Dashboard visualisation
├── data/                      # Données collectées
│   ├── market_data.json       # Données marché
│   └── news_feeds.json        # Actualités
├── outputs/                   # Résultats analyse
│   ├── candaulyse.json        # Analyse LLM
│   └── *.html                # Dashboards générés
└── README.md                 # Documentation
```

## 🎨 Exemples de Sortie

### Dashboard Complet Inclut :
- ✅ **Jauge de Sentiment** du marché
- ✅ **Tableau des Signaux** trading
- ✅ **Graphiques Techniques** avancés
- ✅ **Analyse Fibonacci** et supports/résistances
- ✅ **Volume Profile** détaillé
- ✅ **Heikin-Ashi** et Points & Figures
- ✅ **Rapport Textuel** complet

## 🚀 Axes d'Amélioration Futures

### Version 0.2 Planifiée
- **📄 Export PDF** : Alternative légère au HTML
- **⚙️ Configuration** : Sélection indicateurs personnalisés
- **🔧 Paramétrage** : Fichier config pour timeframes/actifs
- **📈 Backtesting** : Validation stratégies historiques
- **🌐 API REST** : Interface programmatique
- **🔔 Alertes** : Notifications signaux temps réel

### Configuration Future Exemple
```json
{
  "timeframes": ["5d", "30d", "90d", "1y"],
  "indicators": ["RSI", "MACD", "Bollinger", "ATR"],
  "assets": ["^GSPC", "EURUSD=X", "GC=F", "BTC-USD"],
  "output_format": ["html", "pdf", "json"]
}
```

## 📊 Résultats Attendus

| Métrique | Version Actuelle | Version Future |
|----------|------------------|----------------|
| Temps Génération | 2-3 minutes | < 1 minute |
| Taille Dashboard | ~120MB HTML | ~5MB PDF |
| Actifs Supportés | 4 | Illimités |
| Indicateurs | 6+ | Configurables |
| Formats Sortie | HTML | HTML/PDF/JSON |

## 👥 Contribution

Ce projet est ouvert aux contributions selon les guidelines :

1. Fork le repository
2. Créez une branche feature (`git checkout -b feature/AmazingFeature`)
3. Commit vos changements (`git commit -m 'Add AmazingFeature'`)
4. Push sur la branche (`git push origin feature/AmazingFeature`)
5. Ouvrez une Pull Request

## 📄 Licence

**FOSS KPL** - Fourni par roc.re

Ce projet est distribué sous licence FOSS (Free and Open Source Software). 
Pour plus de détails sur les termes de la licence, consultez : **[roc.re](https://roc.re)**

## ⚠️ Avertissement

Ce logiciel est fourni à des fins éducatives et d'analyse. 
Les décisions de trading comportent des risques de perte. 
Toujours effectuer vos propres analyses et consulter des conseillers financiers professionnels.

## 🐛 Support & Issues

Pour rapporter un bug ou suggérer une amélioration :
1. Vérifiez les issues existantes
2. Créez une nouvelle issue avec un template clair
3. Incluez les logs d'erreur et étapes de reproduction

---
**Développé par 1heal (Olivier BENARD - 2025)**