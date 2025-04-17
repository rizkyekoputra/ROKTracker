import logging
from flask import Flask, jsonify, send_from_directory, request
from roktracker.utils.database import HistoricalDatabase
from roktracker.utils.analytics import KingdomAnalytics
from pathlib import Path
from datetime import datetime

app = Flask(__name__)
db = HistoricalDatabase()
analytics = KingdomAnalytics(db)

# Configure logging
logging.basicConfig(
    filename='Webserver.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Serve static files
@app.route('/')
def index():
    return send_from_directory('public_web', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('public_web', path)

# API endpoints
@app.route('/api/kingdom/summary')
def get_kingdom_summary():
    try:
        summary = analytics.get_kingdom_summary()
        return jsonify(summary)
    except Exception as e:
        logger.error(f"Error getting kingdom summary: {str(e)}")
        return jsonify({"error": "Failed to get kingdom summary"}), 500

@app.route('/api/kingdom/trends')
def get_kingdom_trends():
    try:
        df = db.get_kingdom_trends(days=30)
        trends = {
            'dates': df['scan_date'].tolist(),
            'avgPower': df['avg_power'].tolist(),
            'avgKillpoints': df['avg_killpoints'].tolist(),
            'activeGovernors': df['active_governors'].tolist(),
            'totalT4T5Kills': df['total_t4t5_kills'].tolist()
        }
        return jsonify(trends)
    except Exception as e:
        logger.error(f"Error getting kingdom trends: {str(e)}")
        return jsonify({"error": "Failed to get kingdom trends"}), 500

@app.route('/api/governors/top/<metric>')
def get_top_governors(metric):
    try:
        # Get all governors sorted by the metric
        df = db.get_top_governors(metric=metric)
        
        # For each governor, get their 30-day growth analysis
        for idx, row in df.iterrows():
            growth_data = analytics.get_governor_growth_analysis(row['governor_id'])
            if growth_data:
                df.at[idx, 'growth_30d'] = float(growth_data['daily_power_growth'].rstrip('M')) * 1_000_000
        
        # Convert to list of dictionaries
        governors = df.to_dict('records')
        
        return jsonify(governors)
    except Exception as e:
        logger.error(f"Error getting top governors: {str(e)}")
        return jsonify({"error": "Failed to get top governors"}), 500

@app.route('/api/alliances/stats')
def get_alliance_stats():
    try:
        df = db.get_alliance_statistics()
        alliances = df.to_dict('records')
        return jsonify(alliances)
    except Exception as e:
        logger.error(f"Error getting alliance stats: {str(e)}")
        return jsonify({"error": "Failed to get alliance statistics"}), 500

@app.route('/api/governors/activity/<int:days>')
def get_activity_scores(days=30):
    try:
        activity_scores = analytics.get_activity_scores(days=days)
        if activity_scores is None or activity_scores.empty:
            return jsonify([])
        return jsonify(activity_scores.to_dict('records'))
    except Exception as e:
        logger.error(f"Error getting activity scores: {str(e)}")
        return jsonify({"error": "Failed to get activity scores"}), 500

@app.route('/api/governors/compare', methods=['POST'])
def compare_governors():
    try:
        data = request.get_json()
        gov1_value = data.get('governor1')
        gov2_value = data.get('governor2')
        gov1_type = data.get('type1')
        gov2_type = data.get('type2')
        
        if not gov1_value or not gov2_value:
            return jsonify({"error": "Both governor values are required"}), 400        # Get governor IDs first if looking up by name
        if gov1_type != 'id':
            latest_gov1 = db.get_latest_scan_governors()
            gov1_id = next((g['governor_id'] for g in latest_gov1 if g['name'] == gov1_value), None)
            if not gov1_id:
                return jsonify({"error": f"Governor not found: {gov1_value}"}), 404
            gov1_value = gov1_id
            
        if gov2_type != 'id':
            latest_gov2 = db.get_latest_scan_governors()
            gov2_id = next((g['governor_id'] for g in latest_gov2 if g['name'] == gov2_value), None)
            if not gov2_id:
                return jsonify({"error": f"Governor not found: {gov2_value}"}), 404
            gov2_value = gov2_id

        # Get governor history data
        gov1_data = db.get_governor_history(gov1_value)
        gov2_data = db.get_governor_history(gov2_value)
        
        if gov1_data.empty or gov2_data.empty:
            return jsonify({"error": "One or both governors not found"}), 404

        # Get the latest records
        gov1_latest = gov1_data.iloc[-1]
        gov2_latest = gov2_data.iloc[-1]

        # Calculate relative stats (as percentages)
        max_power = max(gov1_latest['power'], gov2_latest['power'])
        max_kp = max(gov1_latest['killpoints'], gov2_latest['killpoints'])
        max_t4t5 = max(gov1_latest['t4t5_kills'] if 't4t5_kills' in gov1_latest else 0,
                      gov2_latest['t4t5_kills'] if 't4t5_kills' in gov2_latest else 0)
        max_deads = max(gov1_latest['dead'] if 'dead' in gov1_latest else 0,
                       gov2_latest['dead'] if 'dead' in gov2_latest else 0)
        max_helps = max(gov1_latest['helps'] if 'helps' in gov1_latest else 0,
                       gov2_latest['helps'] if 'helps' in gov2_latest else 0)
        
        # Calculate activity scores using the activity calculation method
        scores1 = analytics.calculate_activity_scores()
        scores2 = analytics.calculate_activity_scores()
        gov1_activity = next((s['total_score'] for s in scores1 if str(s['governor_id']) == str(gov1_latest['governor_id'])), 0)
        gov2_activity = next((s['total_score'] for s in scores2 if str(s['governor_id']) == str(gov2_latest['governor_id'])), 0)
        max_activity = max(gov1_activity, gov2_activity)

        # Calculate growth rates using the growth analysis method
        growth1 = analytics.get_governor_growth_analysis(gov1_latest['governor_id'])
        growth2 = analytics.get_governor_growth_analysis(gov2_latest['governor_id'])
        gov1_growth = float(growth1['daily_power_growth'].rstrip('M')) if growth1 else 0
        gov2_growth = float(growth2['daily_power_growth'].rstrip('M')) if growth2 else 0
        max_growth = max(gov1_growth, gov2_growth)

        response = {
            'governor1': {
                'name': gov1_latest['name'],
                'stats': [
                    (gov1_latest['power'] / max_power * 100) if max_power > 0 else 0,
                    (gov1_latest['killpoints'] / max_kp * 100) if max_kp > 0 else 0,
                    (gov1_latest['t4t5_kills'] / max_t4t5 * 100) if max_t4t5 > 0 else 0,
                    (gov1_activity / max_activity * 100) if max_activity > 0 else 0,
                    (gov1_growth / max_growth * 100) if max_growth > 0 else 0,
                    (gov1_latest['dead'] / max_deads * 100) if max_deads > 0 else 0,
                    (gov1_latest['helps'] / max_helps * 100) if max_helps > 0 else 0
                ],
                'details': {
                    'id': gov1_latest['governor_id'],
                    'power': gov1_latest['power'],
                    'killPoints': gov1_latest['killpoints'],
                    't4t5Kills': gov1_latest['t4t5_kills'] if 't4t5_kills' in gov1_latest else 0,
                    'deads': gov1_latest['dead'] if 'dead' in gov1_latest else 0,
                    'helps': gov1_latest['helps'] if 'helps' in gov1_latest else 0,
                    'alliance': gov1_latest['alliance']
                }
            },
            'governor2': {
                'name': gov2_latest['name'],
                'stats': [
                    (gov2_latest['power'] / max_power * 100) if max_power > 0 else 0,
                    (gov2_latest['killpoints'] / max_kp * 100) if max_kp > 0 else 0,
                    (gov2_latest['t4t5_kills'] / max_t4t5 * 100) if max_t4t5 > 0 else 0,
                    (gov2_activity / max_activity * 100) if max_activity > 0 else 0,
                    (gov2_growth / max_growth * 100) if max_growth > 0 else 0,
                    (gov2_latest['dead'] / max_deads * 100) if max_deads > 0 else 0,
                    (gov2_latest['helps'] / max_helps * 100) if max_helps > 0 else 0
                ],
                'details': {
                    'id': gov2_latest['governor_id'],
                    'power': gov2_latest['power'],
                    'killPoints': gov2_latest['killpoints'],
                    't4t5Kills': gov2_latest['t4t5_kills'] if 't4t5_kills' in gov2_latest else 0,
                    'deads': gov2_latest['dead'] if 'dead' in gov2_latest else 0,
                    'helps': gov2_latest['helps'] if 'helps' in gov2_latest else 0,
                    'alliance': gov2_latest['alliance']
                }
            }
        }
        
        return jsonify(response)
    except Exception as e:
        logger.error(f"Error comparing governors: {str(e)}")
        return jsonify({"error": "Failed to compare governors"}), 500

def get_latest_scan_info():
    # Get list of scan files in scans_kingdom directory
    scan_dir = Path('scans_kingdom')
    scan_files = list(scan_dir.glob('TOP*-[*].xlsx'))
    
    if not scan_files:
        return None
        
    # Find the most recent file based on filename date
    latest_file = max(scan_files, key=lambda f: datetime.strptime('-'.join(f.stem.split('-')[1:4]), '%Y-%m-%d-%H%M'))
    
    # Extract scan info
    parts = latest_file.stem.split('-')
    if len(parts) >= 5:
        scan_id = parts[-1].strip('[]')
        date_str = '-'.join(parts[1:4])
        scan_date = datetime.strptime(date_str, '%Y-%m-%d-%H%M')
        return {
            'id': scan_id,
            'date': scan_date.strftime('%Y-%m-%d %H:%M'),
            'filename': latest_file.name
        }
    return None

@app.route('/api/kvk/scans')
def get_kvk_scans():
    try:
        # Get list of scan files in scans_kingdom directory
        scan_dir = Path('scans_kingdom')
        if not scan_dir.exists():
            logger.error("scans_kingdom directory not found")
            return jsonify([])
            
        # Look specifically for TOP*.xlsx files
        scan_files = [f for f in scan_dir.glob('TOP*.xlsx') if f.is_file()]
        logger.info(f"Found {len(scan_files)} scan files")
        
        # Format scan data for frontend
        scans = []
        for file in scan_files:
            # Extract date and scan ID from filename
            # Format: TOP300-2025-04-12-3489-[d75rl1g6].xlsx
            parts = file.stem.split('-')
            if len(parts) >= 5:
                try:
                    scan_id = parts[-1].strip('[]')
                    date_parts = parts[1:4]  # [year, month, day]
                    date_str = '-'.join(date_parts)
                    
                    # Parse date ensuring it's valid
                    scan_date = datetime.strptime(date_str, '%Y-%m-%d')
                    
                    scans.append({
                        'id': scan_id,
                        'date': scan_date.strftime('%Y-%m-%d'),
                        'filename': file.name
                    })
                    logger.info(f"Successfully parsed scan file: {file.name}")
                except (ValueError, IndexError) as e:
                    logger.error(f"Error parsing file {file.name}: {str(e)}")
                    continue
        
        # Sort by date, newest first
        scans.sort(key=lambda x: x['date'], reverse=True)
        return jsonify(scans)
    except Exception as e:
        logger.error(f"Error getting KVK scans: {str(e)}")
        return jsonify({"error": f"Failed to get KVK scans: {str(e)}"}), 500

@app.route('/api/kvk/latest')
def get_latest_kvk_scan():
    try:
        latest = get_latest_scan_info()
        if latest:
            return jsonify(latest)
        return jsonify({"error": "No scans found"}), 404
    except Exception as e:
        logger.error(f"Error getting latest KVK scan: {str(e)}")
        return jsonify({"error": "Failed to get latest KVK scan"}), 500

@app.route('/api/kvk/compare', methods=['POST'])
def compare_kvk_scans():
    try:
        data = request.get_json()
        start_scan_id = data.get('startScanId')
        end_scan_id = data.get('endScanId')
        
        if not start_scan_id or not end_scan_id:
            return jsonify({"error": "Both start and end scan IDs are required"}), 400

        # Load scan data
        scan_dir = Path('scans_kingdom')
        # Correct glob pattern to match scan ID within brackets at the end
        start_scan = next((f for f in scan_dir.glob(f'TOP*-*[{start_scan_id}].xlsx')), None)
        end_scan = next((f for f in scan_dir.glob(f'TOP*-*[{end_scan_id}].xlsx')), None)

        if not start_scan or not end_scan:
            return jsonify({"error": "One or both scan files not found"}), 404

        # Get comparison data from analytics
        comparison = analytics.compare_scans(str(start_scan), str(end_scan))
        
        # Format response
        response = {
            'summary': {
                'totalPowerChange': comparison['total_power_change'],
                'averagePowerChange': comparison['avg_power_change'],
                'totalKillsChange': comparison['total_kills_change'],
                'averageKillsChange': comparison['avg_kills_change'],
                'totalT4T5Change': comparison['total_t4t5_change'],
                'totalDeadsChange': comparison['total_deads_change']
            },
            'allianceChanges': comparison['alliance_changes'],
            'individualChanges': comparison['individual_changes']
        }
        
        return jsonify(response)
    except Exception as e:
        logger.error(f"Error comparing KVK scans: {str(e)}")
        return jsonify({"error": f"Failed to compare scans: {str(e)}"}), 500

if __name__ == '__main__':
    # Create public_web directory if it doesn't exist
    Path('public_web').mkdir(exist_ok=True)
    
    try:
        # Run server in development mode
        logger.info("Starting web server on port 5000")
        app.run(host='0.0.0.0', port=5000, debug=True)
    except Exception as e:
        logger.error(f"Server failed to start: {str(e)}")
        raise