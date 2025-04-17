import sqlite3
import pandas as pd
import json
from datetime import datetime, timedelta
from pathlib import Path
from threading import Lock
from queue import Queue
from typing import Dict, Any, Optional
from roktracker.kingdom.types.governor_data import GovernorData
from roktracker.utils.file_manager import load_config
import threading
import logging

# Configure logger
logger = logging.getLogger(__name__)

class CacheEntry:
    def __init__(self, data: Any, expiry: datetime):
        self.data = data
        self.expiry = expiry

class Cache:
    def __init__(self, default_ttl: int = 300):  # default 5 minutes TTL
        self._cache: Dict[str, CacheEntry] = {}
        self._lock = Lock()
        self.default_ttl = default_ttl
        self._local = threading.local()

    def get(self, key: str) -> Optional[Any]:
        if not hasattr(self._local, 'cache'):
            self._local.cache = {}
        if key in self._local.cache:
            entry = self._local.cache[key]
            if entry.expiry > datetime.now():
                return entry.data
            else:
                del self._local.cache[key]
        return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        if not hasattr(self._local, 'cache'):
            self._local.cache = {}
        expiry = datetime.now() + timedelta(seconds=ttl or self.default_ttl)
        self._local.cache[key] = CacheEntry(value, expiry)

    def invalidate(self, key: Optional[str] = None):
        if not hasattr(self._local, 'cache'):
            self._local.cache = {}
        if key:
            self._local.cache.pop(key, None)
        else:
            self._local.cache.clear()

class ConnectionPool:
    def __init__(self, db_path: str, max_connections: int = 5):
        self.db_path = db_path
        self.max_connections = max_connections
        self._local = threading.local()
        self._lock = threading.Lock()
        self._connections = {}
        self._busy = set()

    def get_connection(self) -> sqlite3.Connection:
        """Get a connection for the current thread"""        
        # Check if connection exists and is valid
        if hasattr(self._local, 'connection'):
            try:
                # Test if connection is valid
                self._local.connection.execute("SELECT 1")
                return self._local.connection
            except (sqlite3.Error, sqlite3.ProgrammingError):
                # Connection is invalid, remove it
                try:
                    self._local.connection.close()
                except:
                    pass
                del self._local.connection
        
        # Create a new connection for this thread
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.execute("PRAGMA busy_timeout = 30000")  # 30 second timeout
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA foreign_keys = ON")
        
        # Store the connection in thread-local storage
        self._local.connection = conn
        
        # Register thread cleanup using Python's atexit module
        import atexit
        def cleanup(conn=conn):
            try:
                conn.close()
            except:
                pass
            
        atexit.register(cleanup)
        
        return conn

    def return_connection(self, conn: sqlite3.Connection):
        """Return a connection to the pool"""
        # Keep connection open for thread reuse
        pass

    def close_all(self):
        """Close all connections"""
        with self._lock:
            for conn in self._connections.values():
                try:
                    conn.close()
                except:
                    pass
            self._connections.clear()
            self._busy.clear()
            
            # Close thread-local connections
            if hasattr(self._local, 'connection'):
                try:
                    self._local.connection.close()
                except:
                    pass
                del self._local.connection

class HistoricalDatabase:
    _instance = None
    _lock = Lock()
    db_path: Path
    pool: ConnectionPool
    _cache: Cache

    def __new__(cls, db_path="historical_data.db"):
        with cls._lock:
            # Reset instance if database file doesn't exist
            if cls._instance is not None and not Path(cls._instance.db_path).exists():
                cls._instance = None
                
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance.db_path = Path(db_path)
                cls._instance.db_path.parent.mkdir(parents=True, exist_ok=True)
                cls._instance.pool = ConnectionPool(str(cls._instance.db_path))
                cls._instance._cache = Cache()
                cls._instance._init_db()
            return cls._instance

    def __init__(self, db_path="historical_data.db"):
        # __new__ handles initialization
        pass

    def _init_db(self):
        """Initialize database with required tables"""
        conn = self.pool.get_connection()
        try:
            with conn:
                # Enable foreign key support
                conn.execute("PRAGMA foreign_keys = ON")
                
                # Enable WAL mode for better concurrent access
                conn.execute("PRAGMA journal_mode=WAL")
                
                # Create scans table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS scans (
                        scan_id TEXT PRIMARY KEY,
                        scan_date TIMESTAMP,
                        scan_name TEXT,
                        total_governors INTEGER
                    )
                """)
                
                # Create governor_data table with foreign key
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS governor_data (
                        scan_id TEXT,
                        governor_id TEXT,
                        name TEXT,
                        power INTEGER,
                        killpoints INTEGER,
                        city_hall_level INTEGER,
                        t1_kills INTEGER,
                        t2_kills INTEGER,
                        t3_kills INTEGER,
                        t4_kills INTEGER,
                        t5_kills INTEGER,
                        t4t5_kills INTEGER,
                        total_kills INTEGER,
                        dead INTEGER,
                        ranged_points INTEGER,
                        rss_gathered INTEGER,
                        rss_assistance INTEGER,
                        helps INTEGER,
                        alliance TEXT,
                        FOREIGN KEY(scan_id) REFERENCES scans(scan_id),
                        UNIQUE(scan_id, governor_id)
                    )
                """)
                
                # Create optimized indexes for common queries
                conn.execute("CREATE INDEX IF NOT EXISTS idx_scan_date ON scans(scan_date)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_governor_scan ON governor_data(scan_id, governor_id)")
                
                # New indexes for frequently accessed columns and common queries
                conn.execute("CREATE INDEX IF NOT EXISTS idx_governor_power ON governor_data(power DESC)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_governor_killpoints ON governor_data(killpoints DESC)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_governor_alliance ON governor_data(alliance)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_governor_name ON governor_data(name)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_composite_activity ON governor_data(scan_id, power, killpoints, helps, rss_gathered)")
                
                # Analyze to update statistics for query planner
                conn.execute("ANALYZE")
                
                conn.commit()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to initialize database: {str(e)}")

    def save_scan_data(self, scan_id: str, kingdom_name: str, governors: list):
        """Save scan data to the database"""
        # Invalidate cache when new data is saved
        self._cache.invalidate()
        
        conn = self.pool.get_connection()
        try:
            with conn:
                cursor = conn.cursor()
                
                # First save scan metadata with scan_name and total_governors
                cursor.execute("""
                    INSERT OR IGNORE INTO scans (scan_id, scan_name, scan_date, total_governors)
                    VALUES (?, ?, datetime('now'), ?)
                """, (scan_id, kingdom_name, len(governors)))
                
                # Then save governor data
                for gov in governors:
                    cursor.execute("""
                        INSERT INTO governor_data (
                            scan_id, governor_id, name, power, killpoints, city_hall_level,
                            alliance, t1_kills, t2_kills, t3_kills, t4_kills, t5_kills,
                            t4t5_kills, total_kills, dead, ranged_points, rss_gathered,
                            rss_assistance, helps
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        scan_id,
                        GovernorData.intify_value(gov.id),
                        gov.name,
                        GovernorData.intify_value(gov.power),
                        GovernorData.intify_value(gov.killpoints),
                        gov.city_hall_level,
                        gov.alliance,
                        GovernorData.intify_value(gov.t1_kills),
                        GovernorData.intify_value(gov.t2_kills),
                        GovernorData.intify_value(gov.t3_kills),
                        GovernorData.intify_value(gov.t4_kills),
                        GovernorData.intify_value(gov.t5_kills),
                        GovernorData.intify_value(gov.t45_kills),
                        GovernorData.intify_value(gov.total_kills),
                        GovernorData.intify_value(gov.dead),
                        GovernorData.intify_value(gov.ranged_points),
                        GovernorData.intify_value(gov.rss_gathered),
                        GovernorData.intify_value(gov.rss_assistance),
                        GovernorData.intify_value(gov.helps)
                    ))
                
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Error saving scan data: {str(e)}")
            raise

    def get_all_governors(self):
        """Get list of all unique governors from the latest scan"""
        cache_key = "all_governors"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        query = """
            WITH latest_scan AS (
                SELECT scan_id FROM scans 
                ORDER BY scan_date DESC LIMIT 1
            )
            SELECT DISTINCT governor_id, name
            FROM governor_data g
            JOIN latest_scan ls ON g.scan_id = ls.scan_id
            ORDER BY name
        """
        conn = self.pool.get_connection()
        try:
            df = pd.read_sql_query(query, conn)
            result = df.to_dict('records')
            self._cache.set(cache_key, result)
            return result
        except sqlite3.Error as e:
            logger.error(f"Error getting all governors: {str(e)}")
            return []

    def get_governor_history(self, governor_id=None, start_date=None, end_date=None, days=None):
        """Get historical data for a governor, optionally limited by date range or days"""
        conn = self.pool.get_connection()
        try:
            query = """
                SELECT s.scan_date, g.*
                FROM governor_data g
                JOIN scans s ON g.scan_id = s.scan_id
                WHERE 1=1
            """
            params = []
            
            if governor_id:
                query += " AND g.governor_id = ?"
                params.append(governor_id)
            
            if start_date:
                query += " AND s.scan_date >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND s.scan_date <= ?"
                params.append(end_date)
            
            if days:
                query += " AND s.scan_date >= date('now', ?)"
                params.append(f'-{days} days')
            
            query += " ORDER BY s.scan_date"
            
            df = pd.read_sql_query(query, conn, params=params)

            numeric_columns = ['power', 'killpoints', 't1_kills', 't2_kills', 
                             't3_kills', 't4_kills', 't5_kills', 't4t5_kills',
                             'total_kills', 'dead', 'rss_gathered', 'rss_assistance', 
                             'helps']
            for col in numeric_columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            return df
        except sqlite3.Error as e:
            logger.error(f"Error getting governor history: {str(e)}")
            return pd.DataFrame()

    def get_kingdom_trends(self, days=30):
        cache_key = f"kingdom_trends_{days}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        query = """
            SELECT 
                s.scan_date,
                CAST(AVG(g.power) as INTEGER) as avg_power,
                CAST(AVG(g.killpoints) as INTEGER) as avg_killpoints,
                COUNT(*) as active_governors,
                CAST(SUM(g.t4_kills + g.t5_kills) as INTEGER) as total_t4t5_kills
            FROM governor_data g
            JOIN scans s ON g.scan_id = s.scan_id
            WHERE s.scan_date >= date('now', ?)
            GROUP BY s.scan_id
            ORDER BY s.scan_date
        """
        conn = self.pool.get_connection()
        try:
            df = pd.read_sql_query(query, conn, params=(f'-{days} days',))
            
            # Ensure numeric columns have correct dtypes
            numeric_columns = ['avg_power', 'avg_killpoints', 'active_governors', 
                             'total_t4t5_kills']
            for col in numeric_columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            self._cache.set(cache_key, df)
            return df
        except sqlite3.Error as e:
            logger.error(f"Error getting kingdom trends: {str(e)}")
            return pd.DataFrame()

    def get_top_governors(self, metric='power', limit=300):
        # Handle metric parameter whether it's a dict or string
        if isinstance(metric, dict):
            metric = metric.get('value', 'power')
        elif not isinstance(metric, str):
            metric = str(metric)

        # Validate metric against allowed columns
        allowed_columns = {'power', 'killpoints', 't4t5_kills', 'dead', 'helps', 'rss_gathered', 'rss_assistance'}
        if metric not in allowed_columns:
            metric = 'power'  # Default to power if invalid metric

        query = """
            WITH latest_scan AS (
                SELECT scan_id FROM scans 
                ORDER BY scan_date DESC LIMIT 1
            )
            SELECT g.governor_id, g.name, g.power, g.killpoints, g.alliance,
                   g.t4_kills, g.t5_kills, COALESCE(g.t4_kills, 0) + COALESCE(g.t5_kills, 0) as t4t5_kills,
                   g.dead as deads, g.helps, g.rss_gathered, g.rss_assistance
            FROM governor_data g
            JOIN latest_scan ls ON g.scan_id = ls.scan_id
            WHERE g.{} IS NOT NULL
            ORDER BY g.{} DESC
            LIMIT ?
        """.format(metric, metric)

        conn = self.pool.get_connection()
        try:
            df = pd.read_sql_query(query, conn, params=(limit,))
            numeric_columns = ['power', 'killpoints', 't4_kills', 't5_kills', 't4t5_kills', 'deads', 'helps', 'rss_gathered', 'rss_assistance']
            for col in numeric_columns:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            return df
        except sqlite3.Error as e:
            logger.error(f"Error getting top governors: {str(e)}")
            return pd.DataFrame()
        finally:
            conn.close()

    def get_alliance_statistics(self):
        cache_key = "alliance_stats"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        # Optimized query using index on alliance and pre-aggregation
        query = """
            WITH latest_scan AS (
                SELECT scan_id FROM scans 
                ORDER BY scan_date DESC LIMIT 1
            ),
            alliance_members AS (
                SELECT alliance, COUNT(*) as members
                FROM governor_data g
                JOIN latest_scan ls ON g.scan_id = ls.scan_id
                WHERE alliance IS NOT NULL
                GROUP BY alliance
            ),
            alliance_power AS (
                SELECT alliance,
                       CAST(AVG(power) as INTEGER) as avg_power,
                       CAST(SUM(power) as INTEGER) as total_power
                FROM governor_data g
                JOIN latest_scan ls ON g.scan_id = ls.scan_id
                WHERE alliance IS NOT NULL
                GROUP BY alliance
            ),
            alliance_kills AS (
                SELECT alliance,
                       CAST(AVG(killpoints) as INTEGER) as avg_killpoints,
                       CAST(SUM(t4_kills + t5_kills) as INTEGER) as total_t4t5_kills
                FROM governor_data g
                JOIN latest_scan ls ON g.scan_id = ls.scan_id
                WHERE alliance IS NOT NULL
                GROUP BY alliance
            )
            SELECT 
                am.alliance,
                am.members,
                ap.avg_power,
                ap.total_power,
                ak.avg_killpoints,
                ak.total_t4t5_kills
            FROM alliance_members am
            JOIN alliance_power ap ON am.alliance = ap.alliance
            JOIN alliance_kills ak ON am.alliance = ak.alliance
            ORDER BY ap.total_power DESC
        """

        conn = self.pool.get_connection()
        try:
            df = pd.read_sql_query(query, conn)
            numeric_columns = ['members', 'avg_power', 'total_power', 'avg_killpoints', 'total_t4t5_kills']
            for col in numeric_columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            self._cache.set(cache_key, df)
            return df
        except sqlite3.Error as e:
            logger.error(f"Error getting alliance statistics: {str(e)}")
            return pd.DataFrame()

    def get_latest_scan(self):
        """Get the most recent scan data with summary statistics"""
        query = """
            WITH latest_scan AS (
                SELECT scan_id FROM scans 
                ORDER BY scan_date DESC LIMIT 1
            )
            SELECT 
                s.scan_date,
                CAST(AVG(g.power) as INTEGER) as avg_power,
                CAST(SUM(g.power) as INTEGER) as total_power,
                CAST(AVG(g.killpoints) as INTEGER) as avg_killpoints,
                CAST(SUM(g.killpoints) as INTEGER) as total_kills,
                COUNT(*) as active_governors,
                CAST(SUM(g.power) - (
                    SELECT CAST(SUM(g2.power) as INTEGER)
                    FROM governor_data g2
                    JOIN scans s2 ON g2.scan_id = s2.scan_id
                    WHERE s2.scan_date = (
                        SELECT scan_date FROM scans 
                        WHERE scan_date < s.scan_date 
                        ORDER BY scan_date DESC LIMIT 1
                    )
                ) as INTEGER) as power_change,
                CAST(SUM(g.t4_kills + g.t5_kills) as INTEGER) as total_t4t5
            FROM governor_data g
            JOIN scans s ON g.scan_id = s.scan_id
            JOIN latest_scan ls ON g.scan_id = ls.scan_id
            GROUP BY s.scan_id, s.scan_date
        """
        
        conn = self.pool.get_connection()
        try:
            df = pd.read_sql_query(query, conn)
            return df.to_dict('records')[0] if not df.empty else None
        except sqlite3.Error as e:
            logger.error(f"Error getting latest scan: {str(e)}")
            return None

    def get_latest_scan_governors(self):
        """Get governor data from the most recent scan"""
        query = """
            WITH latest_scan AS (
                SELECT scan_id FROM scans 
                ORDER BY scan_date DESC LIMIT 1
            )
            SELECT g.*, s.scan_date
            FROM governor_data g
            JOIN scans s ON g.scan_id = s.scan_id
            JOIN latest_scan ls ON g.scan_id = ls.scan_id
            ORDER BY g.power DESC
        """
        
        conn = self.pool.get_connection()
        try:
            df = pd.read_sql_query(query, conn)
            return df.to_dict('records')
        except sqlite3.Error as e:
            logger.error(f"Error getting latest scan governors: {str(e)}")
            return []

    def get_previous_scan_governors(self):
        """Get governor data from the previous scan"""
        query = """
            WITH latest_scan_date AS (
                SELECT scan_date FROM scans 
                ORDER BY scan_date DESC LIMIT 1
            )
            SELECT g.*, s.scan_date
            FROM governor_data g
            JOIN scans s ON g.scan_id = s.scan_id
            WHERE s.scan_date = (
                SELECT scan_date FROM scans 
                WHERE scan_date < (SELECT scan_date FROM latest_scan_date)
                ORDER BY scan_date DESC LIMIT 1
            )
            ORDER BY g.power DESC
        """
        
        conn = self.pool.get_connection()
        try:
            df = pd.read_sql_query(query, conn)
            return df.to_dict('records')
        except sqlite3.Error as e:
            logger.error(f"Error getting previous scan governors: {str(e)}")
            return []

    def get_governor_by_id(self, governor_id):
        """Get governor data by ID from the latest scan"""
        query = """
            WITH latest_scan AS (
                SELECT scan_id FROM scans 
                ORDER BY scan_date DESC LIMIT 1
            )
            SELECT g.*
            FROM governor_data g
            JOIN latest_scan ls ON g.scan_id = ls.scan_id
            WHERE g.governor_id = ?
        """
        
        conn = self.pool.get_connection()
        try:
            df = pd.read_sql_query(query, conn, params=(governor_id,))
            return df.to_dict('records')[0] if not df.empty else None
        except sqlite3.Error as e:
            logger.error(f"Error getting governor by ID: {str(e)}")
            return None

    def get_governor_details(self, governor_name):
        """Get governor data by name from the latest scan"""
        query = """
            WITH latest_scan AS (
                SELECT scan_id FROM scans 
                ORDER BY scan_date DESC LIMIT 1
            )
            SELECT g.*
            FROM governor_data g
            JOIN latest_scan ls ON g.scan_id = ls.scan_id
            WHERE g.name = ?
        """
        
        conn = self.pool.get_connection()
        try:
            df = pd.read_sql_query(query, conn, params=(governor_name,))
            return df.to_dict('records')[0] if not df.empty else None
        except sqlite3.Error as e:
            logger.error(f"Error getting governor by name: {str(e)}")
            return None