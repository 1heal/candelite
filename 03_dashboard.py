# dashboard.py - (c) 1heal / Olivier BENARD / KPL Licence / roc.re
import json
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from datetime import datetime
import numpy as np
import ta  # Librairie d'analyse technique

class AdvancedTradingDashboard:
    def __init__(self, analysis_file=None, market_data_file='data/market_data.json'):
        self.timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Charger les données
        if analysis_file and os.path.exists(analysis_file):
            with open(analysis_file, 'r', encoding='utf-8') as f:
                self.analysis = json.load(f)
        else:
            self.analysis = None
            
        with open(market_data_file, 'r', encoding='utf-8') as f:
            self.market_data = json.load(f)
    
    def safe_filename(self, symbol):
        """Convertit un symbole en nom de fichier safe"""
        return symbol.replace('^', 'INDEX_').replace('=', '_').replace('/', '_')
    
    def safe_get_dataframe(self, data):
        """Récupère safely le dataframe en priorisant last_60_days, avec fallback sur last_5_days"""
        if 'last_60_days' in data and data['last_60_days'] and len(data['last_60_days']['dates']) > 10:
            return pd.DataFrame(data['last_60_days'])
        elif 'last_5_days' in data and data['last_5_days'] and len(data['last_5_days']['dates']) > 0:
            return pd.DataFrame(data['last_5_days'])
        else:
            return None
    
    def calculate_technical_indicators(self, df):
        """Calcule tous les indicateurs techniques"""
        try:
            # RSI
            df['RSI'] = ta.momentum.RSIIndicator(df['close'], window=14).rsi()
            
            # MACD
            macd = ta.trend.MACD(df['close'])
            df['MACD'] = macd.macd()
            df['MACD_Signal'] = macd.macd_signal()
            df['MACD_Histogram'] = macd.macd_diff()
            
            # Bollinger Bands
            bollinger = ta.volatility.BollingerBands(df['close'], window=20, window_dev=2)
            df['BB_Upper'] = bollinger.bollinger_hband()
            df['BB_Lower'] = bollinger.bollinger_lband()
            df['BB_Middle'] = bollinger.bollinger_mavg()
            
            # ATR (Average True Range)
            df['ATR'] = ta.volatility.AverageTrueRange(df['high'], df['low'], df['close'], window=14).average_true_range()
            
            return df
        except Exception as e:
            print(f"❌ Erreur indicateurs techniques: {e}")
            return df
    
    def calculate_heikin_ashi(self, df):
        """Calcule les bougies Heikin-Ashi"""
        ha_df = df.copy()
        
        ha_df['HA_Close'] = (df['open'] + df['high'] + df['low'] + df['close']) / 4
        
        ha_df['HA_Open'] = 0.0
        for i in range(len(ha_df)):
            if i == 0:
                ha_df.iloc[i, ha_df.columns.get_loc('HA_Open')] = (df['open'].iloc[i] + df['close'].iloc[i]) / 2
            else:
                ha_df.iloc[i, ha_df.columns.get_loc('HA_Open')] = (ha_df['HA_Open'].iloc[i-1] + ha_df['HA_Close'].iloc[i-1]) / 2
        
        ha_df['HA_High'] = ha_df[['HA_Open', 'HA_Close', 'high']].max(axis=1)
        ha_df['HA_Low'] = ha_df[['HA_Open', 'HA_Close', 'low']].min(axis=1)
        
        return ha_df
    
    def calculate_fibonacci_levels(self, high, low):
        """Calcule les niveaux de Fibonacci"""
        diff = high - low
        return {
            '0.0%': high,
            '23.6%': high - 0.236 * diff,
            '38.2%': high - 0.382 * diff,
            '50.0%': high - 0.5 * diff,
            '61.8%': high - 0.618 * diff,
            '78.6%': high - 0.786 * diff,
            '100.0%': low
        }
    
    def detect_chart_patterns(self, df):
        """Détection basique de patterns chartistes"""
        patterns = []
        
        try:
            # Détection de tendance
            if len(df) >= 5:
                if df['close'].iloc[-1] > df['close'].iloc[-5]:
                    patterns.append("Tendance Haussière")
                else:
                    patterns.append("Tendance Baissière")
                
                # Volatilité
                volatility = df['high'].std() / df['close'].mean()
                if volatility > 0.02:
                    patterns.append("Haute Volatilité")
                else:
                    patterns.append("Basse Volatilité")
                    
        except Exception as e:
            print(f"❌ Erreur détection patterns: {e}")
            
        return patterns if patterns else ["Analyse en cours"]
    
    def create_candlestick_chart(self, symbol, data):
        """Crée un graphique en chandeliers avec TOUS les indicateurs"""
        try:
            df = self.safe_get_dataframe(data)
            if df is None or len(df) < 20:
                return None
                
            df['dates'] = pd.to_datetime(df['dates'])
            
            # Calculer tous les indicateurs
            df = self.calculate_technical_indicators(df)
            
            fig = make_subplots(
                rows=3, cols=1,
                shared_xaxes=True,
                vertical_spacing=0.05,
                subplot_titles=(
                    f'{data["name"]} - Chandeliers avec Indicateurs', 
                    'MACD',
                    'RSI'
                ),
                row_heights=[0.6, 0.2, 0.2]
            )
            
            # Chandeliers avec Bollinger Bands
            fig.add_trace(go.Candlestick(
                x=df['dates'],
                open=df['open'],
                high=df['high'],
                low=df['low'],
                close=df['close'],
                name='Prix'
            ), row=1, col=1)
            
            # Bollinger Bands
            fig.add_trace(go.Scatter(
                x=df['dates'], y=df['BB_Upper'],
                name='BB Upper',
                line=dict(color='rgba(255,0,0,0.3)')
            ), row=1, col=1)
            
            fig.add_trace(go.Scatter(
                x=df['dates'], y=df['BB_Middle'],
                name='BB Middle',
                line=dict(color='rgba(0,255,0,0.3)')
            ), row=1, col=1)
            
            fig.add_trace(go.Scatter(
                x=df['dates'], y=df['BB_Lower'],
                name='BB Lower',
                line=dict(color='rgba(0,0,255,0.3)')
            ), row=1, col=1)
            
            # MACD
            fig.add_trace(go.Scatter(
                x=df['dates'], y=df['MACD'],
                name='MACD',
                line=dict(color='blue')
            ), row=2, col=1)
            
            fig.add_trace(go.Scatter(
                x=df['dates'], y=df['MACD_Signal'],
                name='Signal',
                line=dict(color='red')
            ), row=2, col=1)
            
            fig.add_trace(go.Bar(
                x=df['dates'], y=df['MACD_Histogram'],
                name='Histogram',
                marker_color='gray'
            ), row=2, col=1)
            
            # RSI
            fig.add_trace(go.Scatter(
                x=df['dates'], y=df['RSI'],
                name='RSI',
                line=dict(color='purple')
            ), row=3, col=1)
            
            # Lignes RSI
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=3, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=3, col=1)
            fig.add_hline(y=50, line_dash="dot", line_color="gray", row=3, col=1)
            
            fig.update_layout(
                height=700,
                title="",
                xaxis_rangeslider_visible=False
            )
            
            return fig
            
        except Exception as e:
            print(f"❌ Erreur chandeliers {symbol}: {e}")
            return None
    
    def create_technical_summary(self, symbol, data):
        """Crée un résumé technique sous forme de tableau HTML SIMPLE"""
        try:
            df = self.safe_get_dataframe(data)
            if df is None or len(df) < 20:
                return None
                
            df = self.calculate_technical_indicators(df)
            
            current_rsi = df['RSI'].iloc[-1] if not pd.isna(df['RSI'].iloc[-1]) else 0
            current_macd = df['MACD'].iloc[-1] if not pd.isna(df['MACD'].iloc[-1]) else 0
            current_atr = df['ATR'].iloc[-1] if not pd.isna(df['ATR'].iloc[-1]) else 0
            
            # Signaux
            rsi_signal = "SURACHAT" if current_rsi > 70 else "SURVENTE" if current_rsi < 30 else "NEUTRE"
            macd_signal = "HAUSSIER" if current_macd > 0 else "BAISSIER"
            bb_signal = "SUPÉRIEURE" if df['close'].iloc[-1] > df['BB_Upper'].iloc[-1] else "INFÉRIEURE" if df['close'].iloc[-1] < df['BB_Lower'].iloc[-1] else "DANS BANDES"
            
            patterns = self.detect_chart_patterns(df)
            
            summary_html = f"""
            <div style="overflow-x: auto;">
                <table border="1" style="border-collapse: collapse; width: 100%; background: white;">
                    <thead>
                        <tr style="background: #2c3e50; color: white;">
                            <th colspan="4" style="padding: 12px; text-align: center;">📊 RÉSUMÉ TECHNIQUE - {data['name']}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td style="padding: 8px; font-weight: bold;">RSI (14)</td>
                            <td style="padding: 8px; text-align: center;">{current_rsi:.2f}</td>
                            <td style="padding: 8px; font-weight: bold;">Signal RSI</td>
                            <td style="padding: 8px; text-align: center; color: {'red' if rsi_signal == 'SURACHAT' else 'green' if rsi_signal == 'SURVENTE' else 'orange'}">{rsi_signal}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; font-weight: bold;">MACD</td>
                            <td style="padding: 8px; text-align: center;">{current_macd:.4f}</td>
                            <td style="padding: 8px; font-weight: bold;">Signal MACD</td>
                            <td style="padding: 8px; text-align: center; color: {'green' if macd_signal == 'HAUSSIER' else 'red'}">{macd_signal}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; font-weight: bold;">ATR (14)</td>
                            <td style="padding: 8px; text-align: center;">{current_atr:.4f}</td>
                            <td style="padding: 8px; font-weight: bold;">Bollinger Bands</td>
                            <td style="padding: 8px; text-align: center; color: {'red' if bb_signal == 'SUPÉRIEURE' else 'green' if bb_signal == 'INFÉRIEURE' else 'blue'}">{bb_signal}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; font-weight: bold;">Patterns</td>
                            <td colspan="3" style="padding: 8px; text-align: center;">{', '.join(patterns)}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
            """
            
            return summary_html
            
        except Exception as e:
            print(f"❌ Erreur résumé technique {symbol}: {e}")
            return f"<div>Erreur: {e}</div>"
    
    def create_fibonacci_chart(self, symbol, data):
        """Crée un graphique avec niveaux Fibonacci"""
        try:
            df = self.safe_get_dataframe(data)
            if df is None or len(df) < 20:
                return None
                
            df['dates'] = pd.to_datetime(df['dates'])
            
            high = df['high'].max()
            low = df['low'].min()
            fib_levels = self.calculate_fibonacci_levels(high, low)
            
            fig = go.Figure()
            
            # Prix
            fig.add_trace(go.Scatter(
                x=df['dates'], y=df['close'],
                mode='lines',
                name='Prix',
                line=dict(color='blue', width=2)
            ))
            
            # Niveaux Fibonacci
            for level, price in fib_levels.items():
                color = 'red' if level in ['0.0%', '100.0%'] else 'orange'
                fig.add_hline(y=price, line_dash="dash", line_color=color,
                             annotation_text=f"Fib {level}: {price:.2f}")
            
            fig.update_layout(
                height=400,
                title=f"{data['name']} - Niveaux Fibonacci",
                showlegend=True
            )
            
            return fig
            
        except Exception as e:
            print(f"❌ Erreur Fibonacci {symbol}: {e}")
            return None
    
    def create_volume_profile(self, symbol, data):
        """Crée un Volume Profile détaillé"""
        try:
            df = self.safe_get_dataframe(data)
            if df is None or len(df) < 10:
                return None
            
            # Volume Profile plus précis
            price_bins = 30
            price_levels = np.linspace(df['low'].min(), df['high'].max(), price_bins)
            volume_profile = np.zeros(price_bins)
            
            for idx, row in df.iterrows():
                for i, price in enumerate(price_levels):
                    if row['low'] <= price <= row['high']:
                        volume_profile[i] += row['volume'] / price_bins
            
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=volume_profile,
                y=price_levels,
                orientation='h',
                name='Volume Profile',
                marker_color='lightblue'
            ))
            
            # Points clés
            current_price = data['current_price']
            poc_index = np.argmax(volume_profile)  # Point of Control
            poc_price = price_levels[poc_index]
            
            fig.add_hline(y=current_price, line_dash="dash", line_color="red",
                         annotation_text=f"Actuel: {current_price:.2f}")
            fig.add_hline(y=poc_price, line_dash="dash", line_color="green",
                         annotation_text=f"POC: {poc_price:.2f}")
            
            fig.update_layout(
                height=500,
                title=f"{data['name']} - Volume Profile Détaillé",
                xaxis_title="Volume",
                yaxis_title="Niveau de Prix",
                showlegend=False
            )
            
            return fig
            
        except Exception as e:
            print(f"❌ Erreur Volume Profile {symbol}: {e}")
            return None

    def create_heikin_ashi_chart(self, symbol, data):
        """Crée un graphique Heikin-Ashi"""
        try:
            df = self.safe_get_dataframe(data)
            if df is None or len(df) < 10:
                return None
                
            df['dates'] = pd.to_datetime(df['dates'])
            
            ha_df = self.calculate_heikin_ashi(df)
            
            fig = go.Figure()
            
            fig.add_trace(go.Candlestick(
                x=ha_df['dates'],
                open=ha_df['HA_Open'],
                high=ha_df['HA_High'],
                low=ha_df['HA_Low'],
                close=ha_df['HA_Close'],
                name='Heikin-Ashi'
            ))
            
            fig.update_layout(
                height=400,
                title=f"{data['name']} - Heikin-Ashi",
                xaxis_rangeslider_visible=False
            )
            
            return fig
            
        except Exception as e:
            print(f"❌ Erreur Heikin-Ashi {symbol}: {e}")
            return None

    def create_market_profile(self, symbol, data):
        """Crée un Market Profile simplifié"""
        try:
            df = self.safe_get_dataframe(data)
            if df is None or len(df) < 10:
                return None
            
            price_levels = np.linspace(df['low'].min(), df['high'].max(), 15)
            volume_at_price = []
            
            for price in price_levels:
                volume = 0
                for idx, row in df.iterrows():
                    if row['low'] <= price <= row['high']:
                        volume += row['volume'] / (row['high'] - row['low'] + 1)
                volume_at_price.append(volume)
            
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=volume_at_price,
                y=price_levels,
                orientation='h',
                name='Volume Profile',
                marker_color='lightblue'
            ))
            
            current_price = data['current_price']
            fig.add_hline(y=current_price, line_dash="dash", line_color="red",
                         annotation_text=f"Actuel: {current_price:.2f}")
            
            fig.update_layout(
                height=400,
                title=f"{data['name']} - Market Profile",
                xaxis_title="Volume",
                yaxis_title="Niveau de Prix"
            )
            
            return fig
            
        except Exception as e:
            print(f"❌ Erreur Market Profile {symbol}: {e}")
            return None

    def create_point_figure_chart(self, symbol, data):
        """Crée un graphique Points et Figures simplifié"""
        try:
            df = self.safe_get_dataframe(data)
            if df is None or len(df) < 10:
                return None
                
            box_size = (df['high'].max() - df['low'].min()) * 0.02
            
            changes = df['close'].pct_change().dropna()
            signals = []
            
            for change in changes:
                if abs(change) > box_size:
                    signals.append('X' if change > 0 else 'O')
                else:
                    signals.append('-')
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=df['dates'][1:],
                y=df['close'][1:],
                mode='markers+text',
                marker=dict(size=15, color=['green' if s == 'X' else 'red' if s == 'O' else 'gray' for s in signals]),
                text=signals,
                textposition="middle center"
            ))
            
            fig.update_layout(
                height=400,
                title=f"{data['name']} - Points et Figures",
                showlegend=False
            )
            
            return fig
            
        except Exception as e:
            print(f"❌ Erreur Points et Figures {symbol}: {e}")
            return None

    def create_sentiment_gauge(self):
        """Jauge de sentiment"""
        try:
            if not self.analysis:
                return None
                
            sentiment_map = {'OPTIMISTE': 0.75, 'PRUDENT': 0, 'RISK_OFF': -0.75}
            sentiment = self.analysis.get('overall_sentiment', 'PRUDENT')
            value = sentiment_map.get(sentiment, 0)
            
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=value,
                title={'text': f"SENTIMENT: {sentiment}", 'font': {'size': 16}},
                gauge={
                    'axis': {'range': [-1, 1]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [-1, -0.3], 'color': "#ff4444"},
                        {'range': [-0.3, 0.3], 'color': "#ffaa00"},
                        {'range': [0.3, 1], 'color': "#44ff44"}
                    ]
                }
            ))
            
            fig.update_layout(height=300)
            return fig
            
        except Exception as e:
            print(f"❌ Erreur jauge de sentiment: {e}")
            return None

    def create_signals_table(self):
        """Crée un tableau HTML simple pour les signaux"""
        try:
            if not self.analysis:
                return None
                
            # Créer un tableau HTML simple
            html_table = """
            <div style="overflow-x: auto;">
                <table border="1" style="border-collapse: collapse; width: 100%; background: white;">
                    <thead>
                        <tr style="background: #2E86AB; color: white;">
                            <th style="padding: 10px; text-align: left;">Actif</th>
                            <th style="padding: 10px; text-align: center;">Signal</th>
                            <th style="padding: 10px; text-align: center;">Confiance</th>
                            <th style="padding: 10px; text-align: center;">Tendance</th>
                            <th style="padding: 10px; text-align: center;">Prix Entrée</th>
                            <th style="padding: 10px; text-align: center;">Stop Loss</th>
                            <th style="padding: 10px; text-align: center;">Take Profit</th>
                            <th style="padding: 10px; text-align: center;">Risk/Reward</th>
                        </tr>
                    </thead>
                    <tbody>
            """
            
            for asset, data in self.analysis.get('assets_analysis', {}).items():
                market_info = self.market_data.get(asset, {})
                
                # Déterminer la couleur du signal
                signal_color = {
                    'ACHAT': '#27ae60',
                    'VENTE': '#e74c3c', 
                    'NEUTRE': '#f39c12'
                }.get(data.get('trading_signal', 'NEUTRE'), '#f39c12')
                
                html_table += f"""
                        <tr>
                            <td style="padding: 8px; font-weight: bold;">{market_info.get('name', asset)}</td>
                            <td style="padding: 8px; text-align: center; color: {signal_color}; font-weight: bold;">{data.get('trading_signal', 'N/A')}</td>
                            <td style="padding: 8px; text-align: center;">{data.get('confidence_score', 'N/A')}/10</td>
                            <td style="padding: 8px; text-align: center;">{data.get('current_trend', 'N/A')}</td>
                            <td style="padding: 8px; text-align: center;">{data.get('entry_price', 'N/A')}</td>
                            <td style="padding: 8px; text-align: center;">{data.get('stop_loss', 'N/A')}</td>
                            <td style="padding: 8px; text-align: center;">{data.get('take_profit', 'N/A')}</td>
                            <td style="padding: 8px; text-align: center;">{self._calculate_rr(data)}</td>
                        </tr>
                """
            
            html_table += """
                    </tbody>
                </table>
            </div>
            """
            
            return html_table
            
        except Exception as e:
            print(f"❌ Erreur tableau des signaux: {e}")
            return f"<div>Erreur: {e}</div>"

    def create_risk_overview(self):
        """Crée un tableau simple des facteurs de risques"""
        try:
            if not self.analysis:
                return None
                
            risk_factors = self.analysis.get('key_risk_factors', [])
            
            if not risk_factors:
                return "<p>Aucun facteur de risque identifié</p>"
            
            risk_html = """
            <div style="overflow-x: auto;">
                <table border="1" style="border-collapse: collapse; width: 100%; background: #fff3cd;">
                    <thead>
                        <tr style="background: #856404; color: white;">
                            <th style="padding: 12px; text-align: left;">⚠️ FACTEURS DE RISQUES PRINCIPAUX</th>
                        </tr>
                    </thead>
                    <tbody>
            """
            
            for risk in risk_factors:
                risk_html += f"""
                        <tr>
                            <td style="padding: 10px; border-bottom: 1px solid #ffeaa7;">• {risk}</td>
                        </tr>
                """
            
            risk_html += """
                    </tbody>
                </table>
            </div>
            """
            
            return risk_html
            
        except Exception as e:
            return f"<div>Erreur: {e}</div>"

    def _calculate_rr(self, data):
        """Calcule le ratio risque/récompense"""
        try:
            entry = data.get('entry_price', 0)
            sl = data.get('stop_loss', 0)
            tp = data.get('take_profit', 0)
            
            if entry and sl and tp:
                risk = abs(entry - sl)
                reward = abs(tp - entry)
                return f"1:{reward/risk:.2f}" if risk > 0 else "N/A"
        except:
            pass
        return "N/A"
    
    def generate_csv_summary(self):
        """Génère le fichier CSV du tableau de signaux"""
        try:
            if not self.analysis:
                return None
                
            assets_data = []
            for asset, data in self.analysis.get('assets_analysis', {}).items():
                market_info = self.market_data.get(asset, {})
                assets_data.append({
                    'Actif': market_info.get('name', asset),
                    'Signal': data.get('trading_signal', 'N/A'),
                    'Confiance': data.get('confidence_score', 0),
                    'Tendance': data.get('current_trend', 'N/A'),
                    'Prix Entrée': data.get('entry_price', 'N/A'),
                    'Stop Loss': data.get('stop_loss', 'N/A'),
                    'Take Profit': data.get('take_profit', 'N/A'),
                    'Risk/Reward': self._calculate_rr(data)
                })
            
            df = pd.DataFrame(assets_data)
            csv_file = f"outputs/{self.timestamp}_summary_table.csv"
            df.to_csv(csv_file, index=False)
            print(f"✅ Tableau CSV: {csv_file}")
            return csv_file
            
        except Exception as e:
            print(f"❌ Erreur CSV: {e}")
            return None
    
    def generate_report_text(self):
        """Génère le contenu du rapport texte"""
        content = f"""
{'='*60}
RAPPORT D'ANALYSE TRADING - {self.timestamp}
{'='*60}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

"""
        
        if self.analysis:
            content += f"SENTIMENT GÉNÉRAL: {self.analysis.get('overall_sentiment', 'N/A')}\n"
            content += f"VUE D'ENSEMBLE: {self.analysis.get('market_overview', 'N/A')}\n\n"
            
            content += "SIGNAUX DE TRADING:\n"
            content += "-" * 40 + "\n"
            for asset, data in self.analysis.get('assets_analysis', {}).items():
                market_info = self.market_data.get(asset, {})
                content += f"\n{market_info.get('name', asset)}:\n"
                content += f"  Signal: {data.get('trading_signal', 'N/A')}\n"
                content += f"  Confiance: {data.get('confidence_score', 'N/A')}/10\n"
                content += f"  Prix actuel: {market_info.get('current_price', 'N/A')}\n"
                content += f"  Entry: {data.get('entry_price', 'N/A')}\n"
                content += f"  Stop Loss: {data.get('stop_loss', 'N/A')}\n"
                content += f"  Take Profit: {data.get('take_profit', 'N/A')}\n"
        
        content += "\nDONNÉES MARCHÉ:\n"
        content += "-" * 40 + "\n"
        for symbol, data in self.market_data.items():
            if 'error' not in data:
                content += f"\n{data['name']}:\n"
                content += f"  Prix: ${data.get('current_price', 'N/A'):.2f}\n"
                content += f"  Variation: {data.get('change_percent', 'N/A'):.2f}%\n"
                content += f"  Volume: {data.get('volume', 'N/A'):,}\n"
        
        return content

    def generate_individual_files(self):
        """Génère tous les fichiers individuels AVEC NOUVEAUX INDICATEURS"""
        print("📊 Génération des fichiers individuels COMPLETS...")
        files_generated = []
        
        os.makedirs('outputs', exist_ok=True)
        
        # 1. Jauge de sentiment
        sentiment_fig = self.create_sentiment_gauge()
        if sentiment_fig:
            filename = f"outputs/{self.timestamp}_sentiment.html"
            sentiment_fig.write_html(filename)
            files_generated.append(filename)
            print(f"✅ Jauge de sentiment: {filename}")
        
        # 2. Tableau des signaux (HTML simple)
        signals_html = self.create_signals_table()
        if signals_html:
            filename = f"outputs/{self.timestamp}_signals.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <meta charset="utf-8">
                    <title>Signaux de Trading</title>
                </head>
                <body>
                    <h2>📈 Signaux de Trading</h2>
                    {signals_html}
                </body>
                </html>
                """)
            files_generated.append(filename)
            print(f"✅ Tableau signaux: {filename}")
        
        # 3. Facteurs de risques (HTML simple)
        risk_html = self.create_risk_overview()
        if risk_html:
            filename = f"outputs/{self.timestamp}_risks.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <meta charset="utf-8">
                    <title>Facteurs de Risques</title>
                </head>
                <body>
                    <h2>⚠️ Facteurs de Risques</h2>
                    {risk_html}
                </body>
                </html>
                """)
            files_generated.append(filename)
            print(f"✅ Facteurs de risques: {filename}")
        
        # 4. Graphiques pour chaque actif (TOUS LES NOUVEAUX INDICATEURS)
        for symbol, data in self.market_data.items():
            if 'error' in data:
                continue
                
            safe_symbol = self.safe_filename(symbol)
            name = data['name']
            
            # Chandeliers avec TOUS les indicateurs
            candlestick_fig = self.create_candlestick_chart(symbol, data)
            if candlestick_fig:
                filename = f"outputs/{self.timestamp}_{safe_symbol}_candlestick.html"
                candlestick_fig.write_html(filename)
                files_generated.append(filename)
                print(f"✅ Chandeliers avancés {name}: {filename}")
            
            # Résumé technique (TABLEAU HTML SIMPLE)
            technical_html = self.create_technical_summary(symbol, data)
            if technical_html:
                filename = f"outputs/{self.timestamp}_{safe_symbol}_technical.html"
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"""
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <meta charset="utf-8">
                        <title>Analyse Technique - {name}</title>
                    </head>
                    <body>
                        <h2>📊 Analyse Technique - {name}</h2>
                        {technical_html}
                    </body>
                    </html>
                    """)
                files_generated.append(filename)
                print(f"✅ Résumé technique {name}: {filename}")
            
            # Fibonacci
            fib_fig = self.create_fibonacci_chart(symbol, data)
            if fib_fig:
                filename = f"outputs/{self.timestamp}_{safe_symbol}_fibonacci.html"
                fib_fig.write_html(filename)
                files_generated.append(filename)
                print(f"✅ Fibonacci {name}: {filename}")
            
            # Volume Profile détaillé
            volume_fig = self.create_volume_profile(symbol, data)
            if volume_fig:
                filename = f"outputs/{self.timestamp}_{safe_symbol}_volume.html"
                volume_fig.write_html(filename)
                files_generated.append(filename)
                print(f"✅ Volume Profile {name}: {filename}")
            
            # Heikin-Ashi
            heikin_fig = self.create_heikin_ashi_chart(symbol, data)
            if heikin_fig:
                filename = f"outputs/{self.timestamp}_{safe_symbol}_heikin.html"
                heikin_fig.write_html(filename)
                files_generated.append(filename)
                print(f"✅ Heikin-Ashi {name}: {filename}")
            
            # Market Profile
            profile_fig = self.create_market_profile(symbol, data)
            if profile_fig:
                filename = f"outputs/{self.timestamp}_{safe_symbol}_profile.html"
                profile_fig.write_html(filename)
                files_generated.append(filename)
                print(f"✅ Market Profile {name}: {filename}")
            
            # Points et Figures
            pnf_fig = self.create_point_figure_chart(symbol, data)
            if pnf_fig:
                filename = f"outputs/{self.timestamp}_{safe_symbol}_pnf.html"
                pnf_fig.write_html(filename)
                files_generated.append(filename)
                print(f"✅ Points et Figures {name}: {filename}")
        
        # 5. Rapport texte
        report_content = self.generate_report_text()
        if report_content:
            filename = f"outputs/{self.timestamp}_rapport.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(report_content)
            files_generated.append(filename)
            print(f"✅ Rapport texte: {filename}")
        
        # 6. Fichier CSV
        csv_file = self.generate_csv_summary()
        if csv_file:
            files_generated.append(csv_file)
        
        return files_generated

    def combine_all_files(self, files_list):
        """Combine tous les fichiers en un seul HTML selon votre méthode"""
        print("\n🔄 Combinaison de tous les fichiers en un seul dashboard...")
        
        # Début du HTML combiné
        output = """<!DOCTYPE html>
<html>
<head>
    <meta charset='utf-8'>
    <title>Dashboard Trading Complet - {}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background: #f5f5f5;
        }}
        .section {{
            background: white;
            margin: 20px 0;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }}
        .section-title {{
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
            margin-top: 0;
        }}
        .asset-section {{
            background: #f8f9fa;
            border-left: 4px solid #3498db;
        }}
    </style>
</head>
<body>
    <h1 style="text-align: center; color: #2c3e50;">📊 DASHBOARD TRADING COMPLET</h1>
    <p style="text-align: center; color: #666;">Généré le: {}</p>
    <hr>
""".format(self.timestamp, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # Mapping des noms de fichiers vers des titres lisibles
        title_mapping = {
            'sentiment': '🎯 SENTIMENT DU MARCHÉ',
            'signals': '📈 TABLEAU DES SIGNAUX',
            'risks': '⚠️ FACTEURS DE RISQUES',
            'candlestick': '🕯️ CHANDELIERS AVEC INDICATEURS',
            'technical': '📊 RÉSUMÉ TECHNIQUE',
            'fibonacci': '📐 NIVEAUX FIBONACCI',
            'volume': '📈 VOLUME PROFILE DÉTAILLÉ',
            'heikin': '📊 HEIKIN-ASHI',
            'profile': '📊 MARKET PROFILE', 
            'pnf': '⚫⚪ POINTS & FIGURES',
            'rapport': '📄 RAPPORT COMPLET'
        }
        
        # Asset names mapping
        asset_names = {
            'INDEX_DJI': 'DOW JONES',
            'INDEX_GSPC': 'S&P 500',
            'EURUSD_X': 'EUR/USD',
            'GC_F': 'OR'
        }
        
        # Traiter chaque fichier dans l'ordre logique
        for file_path in files_list:
            filename = os.path.basename(file_path)
            
            # Déterminer le titre de la section
            section_title = "Graphique"
            for key, title in title_mapping.items():
                if key in filename:
                    section_title = title
                    # Ajouter le nom de l'actif si applicable
                    for asset_key, asset_name in asset_names.items():
                        if asset_key in filename:
                            section_title += f" - {asset_name}"
                            break
                    break
            
            output += f"<div class='section{ ' asset-section' if any(asset in filename for asset in asset_names.keys()) else ''}'>\n"
            output += f"<h2 class='section-title'>{section_title}</h2>\n"
            
            # Lire et ajouter le contenu du fichier
            try:
                with open(file_path, "r", encoding="utf-8") as fd:
                    content = fd.read()
                    # Pour les fichiers HTML, extraire seulement le body content si nécessaire
                    if file_path.endswith('.html'):
                        if '<body>' in content:
                            # Extraire le contenu entre <body> et </body>
                            body_content = content.split('<body>')[1].split('</body>')[0]
                            output += body_content
                        else:
                            output += content
                    else:  # Fichier texte
                        output += f"<pre>{content}</pre>"
            except Exception as e:
                output += f"<p>Erreur lors du chargement: {e}</p>"
            
            output += "</div>\n"
            output += "<hr>\n"
        
        output += """
</body>
</html>"""
        
        # Sauvegarder le fichier combiné
        combined_file = f"outputs/{self.timestamp}_DASHBOARD_FINAL.html"
        with open(combined_file, "w", encoding="utf-8") as out:
            out.write(output)
        
        print(f"✅ DASHBOARD COMBINÉ: {combined_file}")
        return combined_file
    
    def generate_complete_dashboard(self):
        """Génère le dashboard complet selon votre méthode"""
        print("\n🎯 DÉMARRAGE GÉNÉRATION DASHBOARD COMPLET")
        print("=" * 50)
        
        # 1. Générer tous les fichiers individuels
        files_list = self.generate_individual_files()
        
        # 2. Combiner tous les fichiers en un seul
        final_dashboard = self.combine_all_files(files_list)
        
        print(f"\n{'='*60}")
        print("✅ DASHBOARD FINAL GÉNÉRÉ AVEC SUCCÈS!")
        print(f"{'='*60}")
        print(f"📁 Fichier final: {final_dashboard}")
        print(f"📊 Total fichiers combinés: {len(files_list)}")
        print("💡 Ouvrez le fichier dans votre navigateur pour l'analyse complète")
        
        return final_dashboard

def main():
    try:
        analysis_file = 'outputs/candaulyse.json' if os.path.exists('outputs/candaulyse.json') else None
        
        dashboard = AdvancedTradingDashboard(analysis_file=analysis_file)
        dashboard_file = dashboard.generate_complete_dashboard()
        
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()