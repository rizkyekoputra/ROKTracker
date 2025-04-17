import logging
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from datetime import datetime, timedelta
from pathlib import Path
from scipy import stats
from scipy.signal import savgol_filter
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from sklearn.preprocessing import StandardScaler
from sklearn.covariance import EllipticEnvelope
from .database import HistoricalDatabase
from .file_manager import load_config

# Configure logger
logger = logging.getLogger(__name__)

class KingdomAnalytics:
    def __init__(self, db: HistoricalDatabase):
        self.db = db

    def create_power_trend_plot(self):
        df = self.db.get_kingdom_trends(days=30)
        fig = Figure(figsize=(8, 4))
        ax = fig.add_subplot(111)
        
        if len(df) > 0:
            ax.plot(pd.to_datetime(df['scan_date']), df['avg_power'] / 1_000_000, marker='o')
        
        ax.set_title('Average Governor Power Trend')
        ax.set_xlabel('Date')
        ax.set_ylabel('Average Power (Million)')
        ax.grid(True)
        fig.autofmt_xdate()
        
        return FigureCanvasQTAgg(fig)

    def create_killpoints_trend_plot(self):
        df = self.db.get_kingdom_trends(days=30)
        fig = Figure(figsize=(8, 4))
        ax = fig.add_subplot(111)
        
        if len(df) > 0:
            ax.plot(pd.to_datetime(df['scan_date']), df['avg_killpoints'] / 1_000_000, marker='o', color='red')
        
        ax.set_title('Average Kill Points Trend')
        ax.set_xlabel('Date')
        ax.set_ylabel('Average Kill Points (Million)')
        ax.grid(True)
        fig.autofmt_xdate()
        
        return FigureCanvasQTAgg(fig)

    def create_t4t5_kills_trend_plot(self):
        df = self.db.get_kingdom_trends(days=30)
        fig = Figure(figsize=(8, 4))
        ax = fig.add_subplot(111)
        
        if len(df) > 0:
            ax.plot(pd.to_datetime(df['scan_date']), df['total_t4t5_kills'] / 1_000_000, marker='o', color='purple')
        
        ax.set_title('Total T4/T5 Kills Trend')
        ax.set_xlabel('Date')
        ax.set_ylabel('Total T4/T5 Kills (Million)')
        ax.grid(True)
        fig.autofmt_xdate()
        
        return FigureCanvasQTAgg(fig)

    def create_alliance_power_distribution(self):
        df = self.db.get_alliance_statistics()
        fig = Figure(figsize=(10, 5))
        ax = fig.add_subplot(111)
        
        if len(df) > 0:
            # Sort by total power and get top 10
            df = df.nlargest(10, 'total_power')
            
            # Create bar plot
            bars = ax.bar(range(len(df)), df['total_power'] / 1_000_000)
            
            # Add value labels on top of bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height):,}M',
                       ha='center', va='bottom')
            
            # Set x-axis ticks and labels properly
            ax.set_xticks(range(len(df)))
            ax.set_xticklabels(df['alliance'], rotation=45, ha='right')
        
        ax.set_title('Top 10 Alliances by Total Power')
        ax.set_xlabel('Alliance')
        ax.set_ylabel('Total Power (Million)')
        fig.tight_layout()
        
        return FigureCanvasQTAgg(fig)

    def get_kingdom_summary(self):
        """Returns a dictionary with key kingdom statistics"""
        df_trends = self.db.get_kingdom_trends(days=30)
        df_alliances = self.db.get_alliance_statistics()
        
        if len(df_trends) > 1:  # Need at least 2 data points
            latest = df_trends.iloc[-1]
            first = df_trends.iloc[0]
            
            # Calculate power change with protection against division by zero
            if first['avg_power'] != 0:
                power_change = ((latest['avg_power'] - first['avg_power']) / first['avg_power']) * 100
            else:
                power_change = 100 if latest['avg_power'] > 0 else 0
            
            # Calculate KP change with protection against division by zero
            if first['avg_killpoints'] != 0:
                kp_change = ((latest['avg_killpoints'] - first['avg_killpoints']) / first['avg_killpoints']) * 100
            else:
                kp_change = 100 if latest['avg_killpoints'] > 0 else 0
            
            # Format with absolute values for display
            return {
                'active_governors': int(latest['active_governors']),
                'total_alliances': len(df_alliances),
                'avg_power': f"{latest['avg_power']/1_000_000:.1f}M",
                'power_change': f"{power_change:+.1f}%",
                'avg_killpoints': f"{latest['avg_killpoints']/1_000_000:.1f}M",
                'kp_change': f"{kp_change:+.1f}%",
                'total_t4t5': f"{latest['total_t4t5_kills']/1_000_000:.1f}M"
            }
        return None

    def get_governor_growth_analysis(self, governor_id):
        """Analyzes growth trends for a specific governor"""
        df = self.db.get_governor_history(governor_id)
        if len(df) < 2:
            return None
            
        first = df.iloc[0]
        latest = df.iloc[-1]
        
        power_growth = latest['power'] - first['power']
        kp_growth = latest['killpoints'] - first['killpoints']
        days = (pd.to_datetime(latest['scan_date']) - pd.to_datetime(first['scan_date'])).days

        # Handle division by zero if days is 0
        daily_power_growth_str = f"{(power_growth/days)/1_000_000:.2f}M" if days > 0 else "0.00M"
        daily_kp_growth_str = f"{(kp_growth/days)/1_000_000:.2f}M" if days > 0 else "0.00M"
        
        return {
            'name': latest['name'],
            'days_tracked': days,
            'power_growth': f"{power_growth/1_000_000:+.1f}M",
            'daily_power_growth': daily_power_growth_str,
            'kp_growth': f"{kp_growth/1_000_000:+.1f}M",
            'daily_kp_growth': daily_kp_growth_str
        }

    def create_governor_comparison_plot(self, governor_ids):
        """Creates a multi-line plot comparing multiple governors' power and kill points over time"""
        fig = Figure(figsize=(12, 6))
        power_ax = fig.add_subplot(121)
        kp_ax = fig.add_subplot(122)
        
        # Use a simple color cycle instead of Set3 colormap
        colors = ['#8dd3c7', '#ffffb3', '#bebada', '#fb8072', '#80b1d3', '#fdb462',
                 '#b3de69', '#fccde5', '#d9d9d9', '#bc80bd', '#ccebc5', '#ffed6f']
        
        for gov_id, color in zip(governor_ids, colors[:len(governor_ids)]):
            df = self.db.get_governor_history(gov_id)
            if len(df) > 0:
                dates = pd.to_datetime(df['scan_date'])
                power_ax.plot(dates, df['power'] / 1_000_000, marker='o', color=color, label=df.iloc[-1]['name'])
                kp_ax.plot(dates, df['killpoints'] / 1_000_000, marker='o', color=color, label=df.iloc[-1]['name'])
        
        power_ax.set_title('Power Comparison')
        power_ax.set_xlabel('Date')
        power_ax.set_ylabel('Power (Million)')
        power_ax.grid(True)
        power_ax.legend()
        
        kp_ax.set_title('Kill Points Comparison')
        kp_ax.set_xlabel('Date')
        kp_ax.set_ylabel('Kill Points (Million)')
        kp_ax.grid(True)
        kp_ax.legend()
        
        fig.autofmt_xdate()
        fig.tight_layout()
        return FigureCanvasQTAgg(fig)

    def compare_governors(self, governor_ids):
        """Returns a detailed comparison of multiple governors"""
        comparisons = []
        
        for gov_id in governor_ids:
            df = self.db.get_governor_history(gov_id)
            if len(df) < 2:
                continue
                
            first = df.iloc[0]
            latest = df.iloc[-1]
            days = (pd.to_datetime(latest['scan_date']) - pd.to_datetime(first['scan_date'])).days
            
            if days == 0:  # Avoid division by zero
                continue
            
            power_growth = latest['power'] - first['power']
            kp_growth = latest['killpoints'] - first['killpoints']
            
            comparisons.append({
                'id': gov_id,
                'name': latest['name'],
                'alliance': latest['alliance'],
                'current_power': latest['power'],
                'power_growth': power_growth,
                'daily_power_growth': power_growth / days,
                'current_kp': latest['killpoints'],
                'kp_growth': kp_growth,
                'daily_kp_growth': kp_growth / days,
                'days_tracked': days
            })
            
        return pd.DataFrame(comparisons)

    def _calculate_moving_average(self, series, window=7):
        """Calculate moving average with the specified window"""
        return series.rolling(window=window, min_periods=1).mean()

    def _calculate_exp_smoothing(self, series, seasons=None):
        """Calculate exponential smoothing, optionally with seasonality"""
        if len(series) < 2:
            return series
        
        if seasons:
            model = ExponentialSmoothing(
                series,
                seasonal_periods=seasons,
                trend='add',
                seasonal='add'
            )
        else:
            model = ExponentialSmoothing(
                series,
                trend='add'
            )
        
        return model.fit().fittedvalues

    def _fit_polynomial(self, x, y, degree=2):
        """Fit polynomial regression of specified degree"""
        coeffs = np.polyfit(x, y, degree)
        poly = np.poly1d(coeffs)
        return poly, coeffs

    def _detect_anomalies(self, data, contamination=0.1):
        """Detect anomalies using Elliptic Envelope"""
        scaler = StandardScaler()
        data_scaled = scaler.fit_transform(data.reshape(-1, 1))
        outlier_detector = EllipticEnvelope(contamination=contamination, random_state=42)
        labels = outlier_detector.fit_predict(data_scaled)
        return labels == -1  # True for anomalies

    def analyze_power_trends(self, days=30):
        """Advanced power trend analysis with multiple statistical methods"""
        df = self.db.get_kingdom_trends(days=days)
        if len(df) < 3:
            return None

        dates = pd.to_datetime(df['scan_date'])
        power_values = df['avg_power'].values
        date_nums = (dates - dates.min()).dt.total_seconds()

        # Calculate various trends
        ma_trend = self._calculate_moving_average(df['avg_power'])
        exp_smooth = self._calculate_exp_smoothing(df['avg_power'])
        
        # Polynomial regression
        poly, coeffs = self._fit_polynomial(date_nums, power_values)
        poly_trend = poly(date_nums)

        # Time series decomposition (if enough data points)
        if len(df) >= 14:  # Need reasonable number of points for decomposition
            try:
                decomposition = seasonal_decompose(
                    df['avg_power'], 
                    period=7,  # Weekly seasonality
                    extrapolate_trend=1
                )
                trend = decomposition.trend
                seasonal = decomposition.seasonal
                residual = decomposition.resid
            except:
                trend = None
                seasonal = None
                residual = None
        else:
            trend = None
            seasonal = None
            residual = None

        # Detect anomalies
        anomalies = self._detect_anomalies(power_values)

        return {
            'dates': dates,
            'original': power_values,
            'moving_average': ma_trend,
            'exp_smoothing': exp_smooth,
            'polynomial': poly_trend,
            'poly_coeffs': coeffs,
            'trend': trend,
            'seasonal': seasonal,
            'residual': residual,
            'anomalies': anomalies,
            'anomaly_dates': dates[anomalies],
            'anomaly_values': power_values[anomalies]
        }

    def analyze_killpoints_trends(self, days=30):
        """Advanced kill points trend analysis with multiple statistical methods"""
        df = self.db.get_kingdom_trends(days=days)
        if len(df) < 3:
            return None

        dates = pd.to_datetime(df['scan_date'])
        kp_values = df['avg_killpoints'].values
        date_nums = (dates - dates.min()).dt.total_seconds()

        # Calculate various trends
        ma_trend = self._calculate_moving_average(df['avg_killpoints'])
        exp_smooth = self._calculate_exp_smoothing(df['avg_killpoints'])
        
        # Polynomial regression
        poly, coeffs = self._fit_polynomial(date_nums, kp_values)
        poly_trend = poly(date_nums)

        # Time series decomposition (if enough data points)
        if len(df) >= 14:
            try:
                decomposition = seasonal_decompose(
                    df['avg_killpoints'], 
                    period=7,  # Weekly seasonality
                    extrapolate_trend=1  # Use 1 period for extrapolation
                )
                trend = decomposition.trend
                seasonal = decomposition.seasonal
                residual = decomposition.resid
            except:
                trend = None
                seasonal = None
                residual = None
        else:
            trend = None
            seasonal = None
            residual = None

        # Detect anomalies
        anomalies = self._detect_anomalies(kp_values)

        return {
            'dates': dates,
            'original': kp_values,
            'moving_average': ma_trend,
            'exp_smoothing': exp_smooth,
            'polynomial': poly_trend,
            'poly_coeffs': coeffs,
            'trend': trend,
            'seasonal': seasonal,
            'residual': residual,
            'anomalies': anomalies,
            'anomaly_dates': dates[anomalies],
            'anomaly_values': kp_values[anomalies]
        }

    def create_advanced_power_trend_plot(self):
        """Creates an enhanced power trend plot with multiple statistical indicators"""
        analysis = self.analyze_power_trends()
        if analysis is None:
            return None

        fig = Figure(figsize=(12, 8))
        
        # Main trend plot
        ax1 = fig.add_subplot(211)
        ax1.plot(analysis['dates'], analysis['original'] / 1_000_000, 'o-', label='Original', alpha=0.5)
        ax1.plot(analysis['dates'], analysis['moving_average'] / 1_000_000, 'r-', label='Moving Average', linewidth=2)
        ax1.plot(analysis['dates'], analysis['exp_smoothing'] / 1_000_000, 'g-', label='Exp Smoothing', linewidth=2)
        ax1.plot(analysis['dates'], analysis['polynomial'] / 1_000_000, 'b--', label='Polynomial Trend', linewidth=2)
        
        # Plot anomalies if any found
        if len(analysis['anomaly_dates']) > 0:
            ax1.scatter(analysis['anomaly_dates'], 
                       analysis['anomaly_values'] / 1_000_000,
                       color='red', marker='x', s=100, label='Anomalies')

        ax1.set_title('Power Trends Analysis')
        ax1.set_xlabel('Date')
        ax1.set_ylabel('Power (Million)')
        ax1.grid(True)
        ax1.legend()

        # Decomposition plot if available
        if analysis['trend'] is not None:
            ax2 = fig.add_subplot(212)
            ax2.plot(analysis['dates'], analysis['trend'] / 1_000_000, 'b-', label='Trend')
            if analysis['seasonal'] is not None:
                ax2.plot(analysis['dates'], analysis['seasonal'] / 1_000_000, 'g-', label='Seasonal')
            if analysis['residual'] is not None:
                ax2.plot(analysis['dates'], analysis['residual'] / 1_000_000, 'r-', label='Residual')
            
            ax2.set_title('Time Series Decomposition')
            ax2.set_xlabel('Date')
            ax2.set_ylabel('Components (Million)')
            ax2.grid(True)
            ax2.legend()

        fig.autofmt_xdate()
        fig.tight_layout()
        return FigureCanvasQTAgg(fig)

    def create_advanced_killpoints_trend_plot(self):
        """Creates an enhanced kill points trend plot with multiple statistical indicators"""
        analysis = self.analyze_killpoints_trends()
        if analysis is None:
            return None

        fig = Figure(figsize=(12, 8))
        
        # Main trend plot
        ax1 = fig.add_subplot(211)
        ax1.plot(analysis['dates'], analysis['original'] / 1_000_000, 'o-', label='Original', alpha=0.5)
        ax1.plot(analysis['dates'], analysis['moving_average'] / 1_000_000, 'r-', label='Moving Average', linewidth=2)
        ax1.plot(analysis['dates'], analysis['exp_smoothing'] / 1_000_000, 'g-', label='Exp Smoothing', linewidth=2)
        ax1.plot(analysis['dates'], analysis['polynomial'] / 1_000_000, 'b--', label='Polynomial Trend', linewidth=2)
        
        # Plot anomalies if any found
        if len(analysis['anomaly_dates']) > 0:
            ax1.scatter(analysis['anomaly_dates'], 
                       analysis['anomaly_values'] / 1_000_000,
                       color='red', marker='x', s=100, label='Anomalies')

        ax1.set_title('Kill Points Trends Analysis')
        ax1.set_xlabel('Date')
        ax1.set_ylabel('Kill Points (Million)')
        ax1.grid(True)
        ax1.legend()

        # Decomposition plot if available
        if analysis['trend'] is not None:
            ax2 = fig.add_subplot(212)
            ax2.plot(analysis['dates'], analysis['trend'] / 1_000_000, 'b-', label='Trend')
            if analysis['seasonal'] is not None:
                ax2.plot(analysis['dates'], analysis['seasonal'] / 1_000_000, 'g-', label='Seasonal')
            if analysis['residual'] is not None:
                ax2.plot(analysis['dates'], analysis['residual'] / 1_000_000, 'r-', label='Residual')
            
            ax2.set_title('Time Series Decomposition')
            ax2.set_xlabel('Date')
            ax2.set_ylabel('Components (Million)')
            ax2.grid(True)
            ax2.legend()

        fig.autofmt_xdate()
        fig.tight_layout()
        return FigureCanvasQTAgg(fig)

    def calculate_activity_scores(self, days=7):
        """Calculate activity scores for governors based on recent activity"""
        scores = []
        
        # Get all governors
        governors = self.db.get_all_governors()
        
        for gov in governors:
            history = self.db.get_governor_history(gov['governor_id'], days)
            if len(history) < 2:
                continue
                
            # Calculate individual scores
            kp_score = self._calculate_kp_score(history)
            resource_score = self._calculate_resource_score(history)
            help_score = self._calculate_help_score(history)
            power_score = self._calculate_power_score(history)
            
            # Calculate total score (weighted average)
            total_score = (
                kp_score * 0.1 +
                resource_score * 0.3 +
                help_score * 0.3 +
                power_score * 0.3
            )
            
            scores.append({
                'governor_id': gov['governor_id'],
                'name': gov['name'],
                'total_score': round(total_score, 2),
                'kp_score': round(kp_score, 2),
                'resource_score': round(resource_score, 2),
                'help_score': round(help_score, 2),
                'power_score': round(power_score, 2),
                'last_updated': datetime.now().isoformat()
            })
        
        return sorted(scores, key=lambda x: x['total_score'], reverse=True)

    def _calculate_kp_score(self, history):
        """Score based on kill points growth rate"""
        if len(history) < 2:
            return 0
        
        daily_changes = []
        for i in range(1, len(history)):
            change = history.iloc[i]['killpoints'] - history.iloc[i-1]['killpoints']
            daily_changes.append(change)
        
        avg_daily_change = np.mean(daily_changes) if daily_changes else 0
        return min(100, max(0, avg_daily_change / 100000))  # Scale score to 0-100

    def _calculate_resource_score(self, history):
        """Score based on resource gathering activity"""
        if len(history) < 2:
            return 0
        
        daily_changes = []
        for i in range(1, len(history)):
            change = history.iloc[i]['resources_gathered'] - history.iloc[i-1]['resources_gathered']
            daily_changes.append(change)
        
        avg_daily_change = np.mean(daily_changes) if daily_changes else 0
        return min(100, max(0, avg_daily_change / 1000000))  # Scale score to 0-100

    def _calculate_help_score(self, history):
        """Score based on help count changes"""
        if len(history) < 2:
            return 0
        
        daily_changes = []
        for i in range(1, len(history)):
            change = history.iloc[i]['helps'] - history.iloc[i-1]['helps']
            daily_changes.append(change)
        
        avg_daily_change = np.mean(daily_changes) if daily_changes else 0
        return min(100, max(0, avg_daily_change / 100))  # Scale score to 0-100

    def _calculate_power_score(self, history):
        """Score based on power growth rate"""
        if len(history) < 2:
            return 0
        
        daily_changes = []
        for i in range(1, len(history)):
            change = history.iloc[i]['power'] - history.iloc[i-1]['power']
            daily_changes.append(change)
        
        avg_daily_change = np.mean(daily_changes) if daily_changes else 0
        return min(100, max(0, avg_daily_change / 100000))  # Scale score to 0-100

    def get_activity_scores(self, days: int = 30) -> pd.DataFrame:
        """
        Calculate activity scores for governors based on multiple metrics using configured weights
        """
        try:
            # Get historical data for the specified timeframe
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            # Get governor data snapshots using a single connection
            conn = self.db.pool.get_connection()
            try:
                # Get all governor data in a single query
                query = """
                    SELECT g.*, s.scan_date
                    FROM governor_data g
                    JOIN scans s ON g.scan_id = s.scan_id
                    WHERE s.scan_date >= ? AND s.scan_date <= ?
                    ORDER BY s.scan_date
                """
                governor_data = pd.read_sql_query(
                    query, 
                    conn,
                    params=(start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d'))
                )
                
                if governor_data.empty:
                    logger.warning("No governor data found for the specified date range")
                    return pd.DataFrame()
                
                logger.info(f"Retrieved {len(governor_data)} governor records")
                
                # Calculate metrics
                activity_scores = pd.DataFrame()
                activity_scores['governor_id'] = governor_data['governor_id'].unique()
                
                # Calculate power growth score
                power_changes = governor_data.groupby('governor_id')['power'].pct_change()
                activity_scores['power_score'] = power_changes.fillna(0).clip(0, 1)
                
                # Calculate killpoints score
                kp_changes = governor_data.groupby('governor_id')['killpoints'].pct_change()
                activity_scores['kp_score'] = kp_changes.fillna(0).clip(0, 1)
                
                # Calculate help score (normalized)
                help_stats = governor_data.groupby('governor_id')['helps'].agg(['mean', 'max'])
                activity_scores['help_score'] = help_stats['mean'] / help_stats['max'].clip(lower=1)
                
                # Calculate resource score (normalized)
                resource_stats = governor_data.groupby('governor_id')[['rss_gathered', 'rss_assistance']].agg(['mean', 'max'])
                activity_scores['resource_score'] = (
                    resource_stats['rss_gathered']['mean'] / resource_stats['rss_gathered']['max'].clip(lower=1) +
                    resource_stats['rss_assistance']['mean'] / resource_stats['rss_assistance']['max'].clip(lower=1)
                ) / 2
                
                # Calculate final activity score as simple average
                activity_scores['activity_score'] = activity_scores[['power_score', 'kp_score', 'help_score', 'resource_score']].mean(axis=1)
                
                return activity_scores
                
            finally:
                conn.close()
                
        except Exception as e:
            logger.error(f"Error in get_activity_scores: {str(e)}")
            return pd.DataFrame()

    def compare_scans(self, start_scan_path: str, end_scan_path: str) -> dict:
        """Compare two kingdom scans and return the differences."""
        try:
            # Get the scan IDs from filenames
            start_scan_id = Path(start_scan_path).stem.split('-')[-1].strip('[]')
            end_scan_id = Path(end_scan_path).stem.split('-')[-1].strip('[]')
            logger.info(f"Comparing scans: Start ID='{start_scan_id}', End ID='{end_scan_id}'")
            logger.info(f"Start path: {start_scan_path}, End path: {end_scan_path}")

            # Get data for both scans from database
            query = """
                WITH scan_data AS (
                    SELECT 
                        g.*,
                        s.scan_date
                    FROM governor_data g
                    JOIN scans s ON g.scan_id = s.scan_id
                    WHERE g.scan_id IN (?, ?)
                )
                SELECT *
                FROM scan_data
            """
            conn = self.db.pool.get_connection()
            df = pd.read_sql_query(query, conn, params=(start_scan_id, end_scan_id))
            logger.info(f"Database query returned {len(df)} rows for scan IDs {start_scan_id} and {end_scan_id}")

            if df.empty:
                logger.error(f"No data found for scan IDs {start_scan_id} or {end_scan_id}")
                raise ValueError("No data found for one or both scans")

            # Split data into start and end scans
            start_data = df[df['scan_id'] == start_scan_id]
            end_data = df[df['scan_id'] == end_scan_id]
            logger.info(f"Start data shape: {start_data.shape}, End data shape: {end_data.shape}")

            # Calculate total changes
            total_power_change = end_data['power'].sum() - start_data['power'].sum()
            avg_power_change = end_data['power'].mean() - start_data['power'].mean()
            total_kills_change = end_data['killpoints'].sum() - start_data['killpoints'].sum()
            avg_kills_change = end_data['killpoints'].mean() - start_data['killpoints'].mean()
            
            # Safely handle T4/T5 kills calculation
            end_t4t5 = (end_data['t4_kills'].fillna(0) + end_data['t5_kills'].fillna(0)).sum()
            start_t4t5 = (start_data['t4_kills'].fillna(0) + start_data['t5_kills'].fillna(0)).sum()
            total_t4t5_change = end_t4t5 - start_t4t5
            
            total_deads_change = end_data['dead'].fillna(0).sum() - start_data['dead'].fillna(0).sum()

            # Calculate alliance changes
            alliance_changes = []
            all_alliances = pd.concat([start_data['alliance'], end_data['alliance']]).unique()
            
            for alliance in all_alliances:
                if pd.isna(alliance):
                    continue
                    
                start_alliance = start_data[start_data['alliance'] == alliance]
                end_alliance = end_data[end_data['alliance'] == alliance]
                
                alliance_changes.append({
                    'alliance': alliance,
                    'powerChange': int(end_alliance['power'].sum() - start_alliance['power'].sum()),
                    'killsChange': int(end_alliance['killpoints'].sum() - start_alliance['killpoints'].sum()),
                    'endMembers': len(end_alliance),
                    'memberChange': len(end_alliance) - len(start_alliance)
                })

            # Sort alliance changes by power change
            alliance_changes.sort(key=lambda x: abs(x['powerChange']), reverse=True)

            # Calculate individual changes by iterating over Series values
            governor_changes = []
            all_governors = pd.concat([start_data['governor_id'], end_data['governor_id']]).unique()
            
            for gov_id in all_governors:
                start_gov = start_data[start_data['governor_id'] == gov_id]
                end_gov = end_data[end_data['governor_id'] == gov_id]
                
                if not end_gov.empty:
                    gov_name = end_gov.iloc[0]['name']
                    gov_alliance = end_gov.iloc[0]['alliance']
                    
                    # Calculate changes safely
                    if not start_gov.empty:
                        power_change = int(end_gov.iloc[0]['power'] - start_gov.iloc[0]['power'])
                        kills_change = int(end_gov.iloc[0]['killpoints'] - start_gov.iloc[0]['killpoints'])
                    else:
                        power_change = int(end_gov.iloc[0]['power'])
                        kills_change = int(end_gov.iloc[0]['killpoints'])
                    
                    governor_changes.append({
                        'name': gov_name,
                        'alliance': gov_alliance,
                        'powerChange': power_change,
                        'killsChange': kills_change
                    })

            # Sort governor changes by absolute power change
            governor_changes.sort(key=lambda x: abs(x['powerChange']), reverse=True)
            logger.info(f"Comparison successful for scans {start_scan_id} and {end_scan_id}")

            return {
                'total_power_change': int(total_power_change),
                'avg_power_change': int(avg_power_change),
                'total_kills_change': int(total_kills_change),
                'avg_kills_change': int(avg_kills_change),
                'total_t4t5_change': int(total_t4t5_change),
                'total_deads_change': int(total_deads_change),
                'alliance_changes': alliance_changes[:10],  # Top 10 alliances
                'individual_changes': governor_changes[:50]  # Top 50 individuals
            }
            
        except Exception as e:
            logger.error(f"Error comparing scans {start_scan_id} and {end_scan_id}: {str(e)}", exc_info=True)
            raise