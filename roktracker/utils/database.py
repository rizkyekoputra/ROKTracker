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

class CacheEntry:
    def __init__(self, data: Any, expiry: datetime):
        self.data = data
        self.expiry = expiry

class Cache:
    def __init__(self, default_ttl: int = 300):  # default 5 minutes TTL
        self._cache: Dict[str, CacheEntry] = {}
        self._lock = Lock()
        self.default_ttl = default_ttl

    def get(self, key: str) -> Optional[Any]:
        with self._lock:
            if key in self._cache:
                entry = self._cache[key]
                if entry.expiry > datetime.now():
                    return entry.data
                else:
                    del self._cache[key]
            return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        with self._lock:
            expiry = datetime.now() + timedelta(seconds=ttl or self.default_ttl)
            self._cache[key] = CacheEntry(value, expiry)

    def invalidate(self, key: Optional[str] = None):
        with self._lock:
            if key:
                self._cache.pop(key, None)
            else:
                self._cache.clear()

class ConnectionPool:
    def __init__(self, db_path: str, max_connections: int = 5):
        self.db_path = db_path
        self.max_connections = max_connections
        self.connections: Queue[sqlite3.Connection] = Queue()
        self.lock = Lock()
        self._initialize_pool()

    def _initialize_pool(self):
        for _ in range(self.max_connections):
            conn = sqlite3.connect(self.db_path)
            conn.execute("PRAGMA foreign_keys = ON")
            self.connections.put(conn)

    def get_connection(self) -> sqlite3.Connection:
        return self.connections.get()

    def return_connection(self, conn: sqlite3.Connection):
        self.connections.put(conn)

    def close_all(self):
        while not self.connections.empty():
            conn = self.connections.get()
            conn.close()

class HistoricalDatabase:
    _instance = None
    _lock = Lock()
    db_path: Path
    pool: ConnectionPool
    _cache: Cache

    def __new__(cls, db_path="historical_data.db"):
        with cls._lock:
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
        try:
            conn = self.pool.get_connection()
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
        finally:
            self.pool.return_connection(conn)

    def save_scan_data(self, scan_id: str, kingdom_name: str, governors: list):
        """Save scan data to the database"""
        # Invalidate cache when new data is saved
        self._cache.invalidate()
        
        conn = self.pool.get_connection()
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
        self.pool.return_connection(conn)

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
        df = pd.read_sql_query(query, conn)
        self.pool.return_connection(conn)
        result = df.to_dict('records')
        self._cache.set(cache_key, result)
        return result

    def get_governor_history(self, governor_id, days=None):
        """Get historical data for a governor, optionally limited to recent days"""
        conn = self.pool.get_connection()
        try:
            # Optimized query using index on governor_id and scan_date
            if days:
                query = """
                    SELECT s.scan_date, g.*
                    FROM governor_data g
                    JOIN scans s ON g.scan_id = s.scan_id
                    WHERE g.governor_id = ?
                    AND s.scan_date >= date('now', ?)
                    ORDER BY s.scan_date
                    /* USING INDEX idx_governor_scan */
                """
                df = pd.read_sql_query(query, conn, 
                                     params=(governor_id, f'-{days} days'))
            else:
                query = """
                    SELECT s.scan_date, g.*
                    FROM governor_data g
                    JOIN scans s ON g.scan_id = s.scan_id
                    WHERE g.governor_id = ?
                    ORDER BY s.scan_date
                    /* USING INDEX idx_governor_scan */
                """
                df = pd.read_sql_query(query, conn, 
                                     params=(governor_id,))

            numeric_columns = ['power', 'killpoints', 't1_kills', 't2_kills', 
                             't3_kills', 't4_kills', 't5_kills', 'dead', 
                             'rss_gathered', 'rss_assistance', 'helps']
            for col in numeric_columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            return df
        finally:
            self.pool.return_connection(conn)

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
        df = pd.read_sql_query(query, conn, 
                             params=(f'-{days} days',))
                             
        # Ensure numeric columns have correct dtypes
        numeric_columns = ['avg_power', 'avg_killpoints', 'active_governors', 
                         'total_t4t5_kills']
        for col in numeric_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        self.pool.return_connection(conn)
        self._cache.set(cache_key, df)
        return df

    def get_top_governors(self, metric='power', limit=10):
        cache_key = f"top_governors_{metric}_{limit}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        # Optimized query using covering index for initial sort
        query = """
            WITH latest_scan AS (
                SELECT scan_id FROM scans 
                ORDER BY scan_date DESC LIMIT 1
            ),
            top_governors AS (
                SELECT governor_id
                FROM governor_data g
                JOIN latest_scan ls ON g.scan_id = ls.scan_id
                ORDER BY g.{} DESC
                LIMIT ?
            )
            SELECT g.governor_id, g.name, g.power, g.killpoints, g.alliance,
                   g.t4_kills, g.t5_kills, g.dead
            FROM governor_data g
            JOIN latest_scan ls ON g.scan_id = ls.scan_id
            JOIN top_governors t ON g.governor_id = t.governor_id
            ORDER BY g.{} DESC
        """.format(metric, metric)

        conn = self.pool.get_connection()
        try:
            df = pd.read_sql_query(query, conn, params=(limit,))
            numeric_columns = ['power', 'killpoints', 't4_kills', 't5_kills', 'dead']
            for col in numeric_columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            self._cache.set(cache_key, df)
            return df
        finally:
            self.pool.return_connection(conn)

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
        finally:
            self.pool.return_connection(conn)