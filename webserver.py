"""
RokTracker Web Dashboard Backend
FastAPI server that provides REST API endpoints for the web dashboard
"""

import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from contextlib import asynccontextmanager
import uvicorn
import asyncio
import json

from roktracker.utils.database import HistoricalDatabase

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize database
db = HistoricalDatabase()

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket client connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"WebSocket client disconnected. Total connections: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error sending message to client: {e}")
                disconnected.append(connection)

        # Remove disconnected clients
        for conn in disconnected:
            try:
                self.active_connections.remove(conn)
            except ValueError:
                pass

manager = ConnectionManager()

# Background task to check for database updates
async def check_for_updates():
    """Background task to monitor database for new scans"""
    last_scan_date = None
    while True:
        try:
            await asyncio.sleep(10)  # Check every 10 seconds

            latest = db.get_latest_scan()
            if latest and latest.get('scan_date') != last_scan_date:
                last_scan_date = latest.get('scan_date')

                # Notify all connected clients
                await manager.broadcast({
                    "type": "new_scan",
                    "data": latest,
                    "timestamp": datetime.now().isoformat()
                })
                logger.info(f"New scan detected and broadcasted: {last_scan_date}")
        except Exception as e:
            logger.error(f"Error in update checker: {e}")

# Lifespan context manager for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting RokTracker Web Server...")
    task = asyncio.create_task(check_for_updates())
    logger.info("Background update checker started")

    yield

    # Shutdown
    logger.info("Shutting down RokTracker Web Server...")
    task.cancel()
    # Close all WebSocket connections
    for connection in manager.active_connections[:]:
        try:
            await connection.close()
        except:
            pass

# Initialize FastAPI app
app = FastAPI(
    title="RokTracker API",
    description="REST API for RokTracker Web Dashboard",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS to allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Get the base directory of the project
BASE_DIR = Path(__file__).resolve().parent
DIST_DIR = BASE_DIR / "webapp" / "dist"
ASSETS_DIR = DIST_DIR / "assets"

# Pydantic models for request/response
class GovernorResponse(BaseModel):
    governor_id: str
    name: str
    power: int
    killpoints: int
    alliance: Optional[str]
    t4_kills: Optional[int]
    t5_kills: Optional[int]
    t4t5_kills: Optional[int]
    dead: Optional[int]
    helps: Optional[int]
    rss_gathered: Optional[int]
    rss_assistance: Optional[int]
    kvk_points: Optional[int]  # KvK Points: (T4*10 + T5*20 + Deaths*1)

class ScanSummary(BaseModel):
    scan_id: str
    scan_date: str
    scan_name: str
    total_governors: int

class DashboardSummary(BaseModel):
    latest_scan_date: Optional[str]
    total_governors: int
    avg_power: int
    total_power: int
    avg_killpoints: int
    total_killpoints: int
    power_change: Optional[int]
    total_t4t5: int

class AllianceStats(BaseModel):
    alliance: str
    members: int
    avg_power: int
    total_power: int
    avg_killpoints: int
    total_t4t5_kills: int

# API Endpoints

@app.get("/api")
async def root():
    """Root endpoint - API information"""
    return {
        "name": "RokTracker API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "scans": "/api/scans",
            "governors": "/api/governors",
            "alliances": "/api/alliances",
            "trends": "/api/trends",
            "dashboard": "/api/dashboard/summary"
        }
    }

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Test database connection
        latest = db.get_latest_scan()
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail="Database connection failed")

@app.get("/api/dashboard/summary", response_model=DashboardSummary)
async def get_dashboard_summary():
    """Get summary statistics for the dashboard"""
    try:
        latest = db.get_latest_scan()

        if not latest:
            return DashboardSummary(
                latest_scan_date=None,
                total_governors=0,
                avg_power=0,
                total_power=0,
                avg_killpoints=0,
                total_killpoints=0,
                power_change=None,
                total_t4t5=0
            )

        return DashboardSummary(
            latest_scan_date=latest.get('scan_date'),
            total_governors=latest.get('active_governors', 0),
            avg_power=latest.get('avg_power', 0),
            total_power=latest.get('total_power', 0),
            avg_killpoints=latest.get('avg_killpoints', 0),
            total_killpoints=latest.get('total_kills', 0),
            power_change=latest.get('power_change'),
            total_t4t5=latest.get('total_t4t5', 0)
        )
    except Exception as e:
        logger.error(f"Error getting dashboard summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/scans/latest")
async def get_latest_scan():
    """Get the most recent scan data"""
    try:
        scan = db.get_latest_scan()
        if not scan:
            raise HTTPException(status_code=404, detail="No scans found")
        return scan
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting latest scan: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/scans/list")
async def get_scans_list(limit: int = Query(50, ge=1, le=500)):
    """Get list of all scans"""
    try:
        conn = db.pool.get_connection()
        query = """
            SELECT scan_id, scan_date, scan_name, total_governors, war_title
            FROM scans
            ORDER BY scan_date DESC
            LIMIT ?
        """
        import pandas as pd
        df = pd.read_sql_query(query, conn, params=(limit,))
        return df.to_dict('records')
    except Exception as e:
        logger.error(f"Error getting scans list: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/scans/compare")
async def compare_scans(
    scan_id_1: Optional[str] = Query(None, description="First scan ID to compare"),
    scan_id_2: Optional[str] = Query(None, description="Second scan ID to compare")
):
    """Compare two scans and return detailed differences. If scan IDs are not provided, compares latest vs previous."""
    try:
        result = db.compare_scans(scan_id_1, scan_id_2)

        if 'error' in result:
            raise HTTPException(status_code=400, detail=result['error'])

        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error comparing scans: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/scans/diff-summary")
async def get_scan_diff_summary(
    scan_id_1: Optional[str] = Query(None, description="First scan ID to compare"),
    scan_id_2: Optional[str] = Query(None, description="Second scan ID to compare")
):
    """Get quick summary of differences between two scans"""
    try:
        summary = db.get_scan_diff_summary(scan_id_1, scan_id_2)

        if not summary:
            raise HTTPException(status_code=404, detail="Not enough scans to compare")

        return summary
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting scan diff summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/governors")
async def get_governors(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=500),
    sort_by: str = Query("power", pattern="^(power|killpoints|t4t5_kills|kvk_points|name)$"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    alliance: Optional[str] = None,
    search: Optional[str] = None,
    power_min: Optional[int] = Query(None, ge=0),
    power_max: Optional[int] = Query(None, ge=0),
    killpoints_min: Optional[int] = Query(None, ge=0),
    killpoints_max: Optional[int] = Query(None, ge=0),
    t4t5_kills_min: Optional[int] = Query(None, ge=0),
    t4t5_kills_max: Optional[int] = Query(None, ge=0),
    compare_scan_id: Optional[str] = Query(None, description="Scan ID to compare against (for war gains). If not provided, uses previous scan."),
    war_title: Optional[str] = Query(None, description="Filter scans by war title"),
    base_scan_id: Optional[str] = Query(None, description="Base scan ID (older scan) for manual comparison"),
    current_scan_id: Optional[str] = Query(None, description="Current scan ID (newer scan) for manual comparison")
):
    """Get paginated list of governors with filtering and sorting. Supports dual scan selection for manual comparison."""
    try:
        conn = db.pool.get_connection()
        import pandas as pd

        # Initialize variables
        latest_scan_id = None

        logger.info(f"Governors API called - base_scan_id: {base_scan_id}, current_scan_id: {current_scan_id}, compare_scan_id: {compare_scan_id}")

        # Handle manual dual scan selection first
        if base_scan_id and current_scan_id:
            # Manual comparison mode with both scans specified
            logger.info(f"Manual dual scan mode - base: {base_scan_id}, current: {current_scan_id}")

            # Handle 'auto' and 'latest' special values
            if current_scan_id == 'latest':
                # Get actual latest scan ID
                latest_scan_query = "SELECT scan_id FROM scans ORDER BY scan_date DESC LIMIT 1"
                latest_df = pd.read_sql_query(latest_scan_query, conn)
                if latest_df.empty:
                    return {"data": [], "pagination": {"page": 1, "limit": limit, "total": 0, "pages": 0}}
                latest_scan_id = latest_df.iloc[0]['scan_id']
            else:
                latest_scan_id = current_scan_id

            if base_scan_id == 'auto':
                # Get 2nd latest scan
                prev_scan_query = "SELECT scan_id FROM scans ORDER BY scan_date DESC LIMIT 2"
                prev_df = pd.read_sql_query(prev_scan_query, conn)
                if len(prev_df) < 2:
                    compare_scan_id = None  # Fall back to absolute mode
                else:
                    compare_scan_id = prev_df.iloc[1]['scan_id']
            elif base_scan_id == 'none':
                compare_scan_id = None
            else:
                compare_scan_id = base_scan_id

            logger.info(f"Resolved - latest_scan_id: {latest_scan_id}, compare_scan_id: {compare_scan_id}")

            # Set up the comparison query for manual dual scan mode
            if compare_scan_id:
                # Build comparison query with LEFT JOIN to handle governors only in latest scan
                query = """
                    SELECT
                        g1.governor_id,
                        g1.name,
                        g1.power,
                        g1.alliance,
                        COALESCE(g1.t4_kills, 0) - COALESCE(g2.t4_kills, 0) as t4_kills,
                        COALESCE(g1.t5_kills, 0) - COALESCE(g2.t5_kills, 0) as t5_kills,
                        (COALESCE(g1.t4_kills, 0) - COALESCE(g2.t4_kills, 0)) + (COALESCE(g1.t5_kills, 0) - COALESCE(g2.t5_kills, 0)) as t4t5_kills,
                        COALESCE(g1.dead, 0) - COALESCE(g2.dead, 0) as deads,
                        COALESCE(g1.killpoints, 0) - COALESCE(g2.killpoints, 0) as killpoints,
                        COALESCE(g1.helps, 0) - COALESCE(g2.helps, 0) as helps,
                        COALESCE(g1.rss_gathered, 0) - COALESCE(g2.rss_gathered, 0) as rss_gathered,
                        COALESCE(g1.rss_assistance, 0) - COALESCE(g2.rss_assistance, 0) as rss_assistance,
                        ((COALESCE(g1.t4_kills, 0) - COALESCE(g2.t4_kills, 0)) * 10 +
                         (COALESCE(g1.t5_kills, 0) - COALESCE(g2.t5_kills, 0)) * 20 +
                         (COALESCE(g1.dead, 0) - COALESCE(g2.dead, 0)) * 1) as kvk_points
                    FROM governor_data g1
                    LEFT JOIN governor_data g2 ON g1.governor_id = g2.governor_id AND g2.scan_id = ?
                    WHERE g1.scan_id = ?
                """
                params = [compare_scan_id, latest_scan_id]
            else:
                # Fall back to absolute mode
                query = """
                    WITH latest_scan AS (
                        SELECT scan_id FROM scans
                        WHERE scan_id = ?
                    )
                    SELECT
                        g.governor_id,
                        g.name,
                        g.power,
                        g.killpoints,
                        g.alliance,
                        g.t4_kills,
                        g.t5_kills,
                        COALESCE(g.t4_kills, 0) + COALESCE(g.t5_kills, 0) as t4t5_kills,
                        g.dead as deads,
                        g.helps,
                        g.rss_gathered,
                        g.rss_assistance,
                        (COALESCE(g.t4_kills, 0) * 10 + COALESCE(g.t5_kills, 0) * 20 + COALESCE(g.dead, 0) * 1) as kvk_points
                    FROM governor_data g
                    JOIN latest_scan ls ON g.scan_id = ls.scan_id
                    WHERE 1=1
                """
                params = [latest_scan_id]

        # Determine if we're in comparison mode (war gains) or absolute mode
        elif compare_scan_id or compare_scan_id == "auto":
            # Comparison mode: Calculate war gains (differences between scans)

            # Get the latest scan ID (optionally filtered by war_title)
            if war_title:
                latest_scan_query = "SELECT scan_id FROM scans WHERE war_title = ? ORDER BY scan_date DESC LIMIT 1"
                latest_df = pd.read_sql_query(latest_scan_query, conn, params=(war_title,))
            else:
                latest_scan_query = "SELECT scan_id FROM scans ORDER BY scan_date DESC LIMIT 1"
                latest_df = pd.read_sql_query(latest_scan_query, conn)

            if latest_df.empty:
                return {"data": [], "pagination": {"page": 1, "limit": limit, "total": 0, "pages": 0}}
            latest_scan_id = latest_df.iloc[0]['scan_id']

            # Determine comparison scan ID
            if compare_scan_id == "auto" or compare_scan_id is None:
                # Use previous scan (optionally filtered by war_title)
                if war_title:
                    prev_scan_query = "SELECT scan_id FROM scans WHERE war_title = ? ORDER BY scan_date DESC LIMIT 2"
                    prev_df = pd.read_sql_query(prev_scan_query, conn, params=(war_title,))
                else:
                    prev_scan_query = "SELECT scan_id FROM scans ORDER BY scan_date DESC LIMIT 2"
                    prev_df = pd.read_sql_query(prev_scan_query, conn)
                if len(prev_df) < 2:
                    # Not enough scans to compare, fall back to absolute mode
                    compare_scan_id = None
                else:
                    compare_scan_id = prev_df.iloc[1]['scan_id']

            query: str = ""
            params: list[str | int] = []
            if compare_scan_id:
                # Build comparison query with LEFT JOIN to handle governors only in latest scan
                query = """
                    SELECT
                        g1.governor_id,
                        g1.name,
                        g1.power,
                        g1.alliance,
                        COALESCE(g1.t4_kills, 0) - COALESCE(g2.t4_kills, 0) as t4_kills,
                        COALESCE(g1.t5_kills, 0) - COALESCE(g2.t5_kills, 0) as t5_kills,
                        (COALESCE(g1.t4_kills, 0) - COALESCE(g2.t4_kills, 0)) + (COALESCE(g1.t5_kills, 0) - COALESCE(g2.t5_kills, 0)) as t4t5_kills,
                        COALESCE(g1.dead, 0) - COALESCE(g2.dead, 0) as deads,
                        COALESCE(g1.killpoints, 0) - COALESCE(g2.killpoints, 0) as killpoints,
                        COALESCE(g1.helps, 0) - COALESCE(g2.helps, 0) as helps,
                        COALESCE(g1.rss_gathered, 0) - COALESCE(g2.rss_gathered, 0) as rss_gathered,
                        COALESCE(g1.rss_assistance, 0) - COALESCE(g2.rss_assistance, 0) as rss_assistance,
                        ((COALESCE(g1.t4_kills, 0) - COALESCE(g2.t4_kills, 0)) * 10 +
                         (COALESCE(g1.t5_kills, 0) - COALESCE(g2.t5_kills, 0)) * 20 +
                         (COALESCE(g1.dead, 0) - COALESCE(g2.dead, 0)) * 1) as kvk_points
                    FROM governor_data g1
                    LEFT JOIN governor_data g2 ON g1.governor_id = g2.governor_id AND g2.scan_id = ?
                    WHERE g1.scan_id = ?
                """
                params = [compare_scan_id, latest_scan_id]
            else:
                # Fall back to absolute mode if comparison failed
                compare_scan_id = None

        if compare_scan_id is None:
            # Absolute mode: Show total stats from latest scan
            query = """
                WITH latest_scan AS (
                    SELECT scan_id FROM scans
                    ORDER BY scan_date DESC LIMIT 1
                )
                SELECT
                    g.governor_id,
                    g.name,
                    g.power,
                    g.killpoints,
                    g.alliance,
                    g.t4_kills,
                    g.t5_kills,
                    COALESCE(g.t4_kills, 0) + COALESCE(g.t5_kills, 0) as t4t5_kills,
                    g.dead as deads,
                    g.helps,
                    g.rss_gathered,
                    g.rss_assistance,
                    (COALESCE(g.t4_kills, 0) * 10 + COALESCE(g.t5_kills, 0) * 20 + COALESCE(g.dead, 0) * 1) as kvk_points
                FROM governor_data g
                JOIN latest_scan ls ON g.scan_id = ls.scan_id
                WHERE 1=1
            """
            params = []

        # Determine table alias based on mode
        g_alias = "g1" if compare_scan_id else "g"

        # Add alliance filter
        if alliance:
            query += f" AND {g_alias}.alliance = ?"
            params.append(alliance)

        # Add search filter
        if search:
            query += f" AND ({g_alias}.name LIKE ? OR {g_alias}.governor_id LIKE ?)"
            search_param = f"%{search}%"
            params.extend([search_param, search_param])

        # Add power range filters (only in absolute mode)
        if not compare_scan_id:
            if power_min is not None:
                query += f" AND {g_alias}.power >= ?"
                params.append(power_min)
            if power_max is not None:
                query += f" AND {g_alias}.power <= ?"
                params.append(power_max)

        # Note: In comparison mode, killpoints and kills filters apply to the differences
        # Add killpoints range filters
        if killpoints_min is not None:
            if compare_scan_id:
                query += f" AND (COALESCE(g1.killpoints, 0) - COALESCE(g2.killpoints, 0)) >= ?"
            else:
                query += f" AND {g_alias}.killpoints >= ?"
            params.append(killpoints_min)
        if killpoints_max is not None:
            if compare_scan_id:
                query += f" AND (COALESCE(g1.killpoints, 0) - COALESCE(g2.killpoints, 0)) <= ?"
            else:
                query += f" AND {g_alias}.killpoints <= ?"
            params.append(killpoints_max)

        # Add T4/T5 kills range filters
        if t4t5_kills_min is not None:
            if compare_scan_id:
                query += f" AND ((COALESCE(g1.t4_kills, 0) - COALESCE(g2.t4_kills, 0)) + (COALESCE(g1.t5_kills, 0) - COALESCE(g2.t5_kills, 0))) >= ?"
            else:
                query += f" AND (COALESCE({g_alias}.t4_kills, 0) + COALESCE({g_alias}.t5_kills, 0)) >= ?"
            params.append(t4t5_kills_min)
        if t4t5_kills_max is not None:
            if compare_scan_id:
                query += f" AND ((COALESCE(g1.t4_kills, 0) - COALESCE(g2.t4_kills, 0)) + (COALESCE(g1.t5_kills, 0) - COALESCE(g2.t5_kills, 0))) <= ?"
            else:
                query += f" AND (COALESCE({g_alias}.t4_kills, 0) + COALESCE({g_alias}.t5_kills, 0)) <= ?"
            params.append(t4t5_kills_max)

        # Add sorting - handle calculated columns differently based on mode
        if sort_by == 'kvk_points':
            # Sort by the calculated KvK points expression
            if compare_scan_id:
                query += f" ORDER BY ((COALESCE(g1.t4_kills, 0) - COALESCE(g2.t4_kills, 0)) * 10 + (COALESCE(g1.t5_kills, 0) - COALESCE(g2.t5_kills, 0)) * 20 + (COALESCE(g1.dead, 0) - COALESCE(g2.dead, 0)) * 1) {order.upper()}"
            else:
                query += f" ORDER BY (COALESCE(g.t4_kills, 0) * 10 + COALESCE(g.t5_kills, 0) * 20 + COALESCE(g.dead, 0) * 1) {order.upper()}"
        elif sort_by == 't4t5_kills':
            # Sort by the calculated t4t5_kills expression
            if compare_scan_id:
                query += f" ORDER BY ((COALESCE(g1.t4_kills, 0) - COALESCE(g2.t4_kills, 0)) + (COALESCE(g1.t5_kills, 0) - COALESCE(g2.t5_kills, 0))) {order.upper()}"
            else:
                query += f" ORDER BY (COALESCE(g.t4_kills, 0) + COALESCE(g.t5_kills, 0)) {order.upper()}"
        elif sort_by == 'killpoints':
            if compare_scan_id:
                query += f" ORDER BY (COALESCE(g1.killpoints, 0) - COALESCE(g2.killpoints, 0)) {order.upper()}"
            else:
                query += f" ORDER BY {g_alias}.{sort_by} {order.upper()}"
        else:
            # Sort by regular database columns
            query += f" ORDER BY {g_alias}.{sort_by} {order.upper()}"

        # Add pagination
        offset = (page - 1) * limit
        query += " LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        df = pd.read_sql_query(query, conn, params=params)

        # Calculate goals based on power (power-based targets)
        # Deaths goal: power * 0.006 (e.g., 100M power = 600,000 deaths)
        # Killpoints goal: power * 0.5 (e.g., 100M power = 50,000,000 killpoints)
        if not df.empty:
            df['death_goal'] = (df['power'] * 0.006).round().astype(int)
            df['killpoints_goal'] = (df['power'] * 0.5).round().astype(int)

        # Get total count for pagination
        if compare_scan_id:
            # Count for comparison mode
            count_query = """
                SELECT COUNT(*) as total
                FROM governor_data g1
                LEFT JOIN governor_data g2 ON g1.governor_id = g2.governor_id AND g2.scan_id = ?
                WHERE g1.scan_id = ?
            """
            count_params = [compare_scan_id, latest_scan_id]
        else:
            # Count for absolute mode
            count_query = """
                WITH latest_scan AS (
                    SELECT scan_id FROM scans
                    ORDER BY scan_date DESC LIMIT 1
                )
                SELECT COUNT(*) as total
                FROM governor_data g
                JOIN latest_scan ls ON g.scan_id = ls.scan_id
                WHERE 1=1
            """
            count_params = []

        # Add filters to count query
        if alliance:
            count_query += f" AND {g_alias}.alliance = ?"
            count_params.append(alliance)

        if search:
            count_query += f" AND ({g_alias}.name LIKE ? OR {g_alias}.governor_id LIKE ?)"
            search_param = f"%{search}%"
            count_params.extend([search_param, search_param])

        # Add power range filters to count query (only in absolute mode)
        if not compare_scan_id:
            if power_min is not None:
                count_query += f" AND {g_alias}.power >= ?"
                count_params.append(power_min)
            if power_max is not None:
                count_query += f" AND {g_alias}.power <= ?"
                count_params.append(power_max)

        # Add killpoints range filters to count query
        if killpoints_min is not None:
            if compare_scan_id:
                count_query += " AND (COALESCE(g1.killpoints, 0) - COALESCE(g2.killpoints, 0)) >= ?"
            else:
                count_query += f" AND {g_alias}.killpoints >= ?"
            count_params.append(killpoints_min)
        if killpoints_max is not None:
            if compare_scan_id:
                count_query += " AND (COALESCE(g1.killpoints, 0) - COALESCE(g2.killpoints, 0)) <= ?"
            else:
                count_query += f" AND {g_alias}.killpoints <= ?"
            count_params.append(killpoints_max)

        # Add T4/T5 kills range filters to count query
        if t4t5_kills_min is not None:
            if compare_scan_id:
                count_query += " AND ((COALESCE(g1.t4_kills, 0) - COALESCE(g2.t4_kills, 0)) + (COALESCE(g1.t5_kills, 0) - COALESCE(g2.t5_kills, 0))) >= ?"
            else:
                count_query += f" AND (COALESCE({g_alias}.t4_kills, 0) + COALESCE({g_alias}.t5_kills, 0)) >= ?"
            count_params.append(t4t5_kills_min)
        if t4t5_kills_max is not None:
            if compare_scan_id:
                count_query += " AND ((COALESCE(g1.t4_kills, 0) - COALESCE(g2.t4_kills, 0)) + (COALESCE(g1.t5_kills, 0) - COALESCE(g2.t5_kills, 0))) <= ?"
            else:
                count_query += f" AND (COALESCE({g_alias}.t4_kills, 0) + COALESCE({g_alias}.t5_kills, 0)) <= ?"
            count_params.append(t4t5_kills_max)

        count_df = pd.read_sql_query(count_query, conn, params=count_params)
        total = int(count_df.iloc[0]['total'])

        # Get war metadata if in comparison mode
        war_metadata = None
        if compare_scan_id is not None:
            scan_info_query = """
                SELECT scan_id, scan_date, scan_name, war_title
                FROM scans
                WHERE scan_id IN (?, ?)
                ORDER BY scan_date DESC
            """
            scan_info_df = pd.read_sql_query(scan_info_query, conn, params=[latest_scan_id, compare_scan_id])  # type: ignore
            if len(scan_info_df) >= 2:
                scan_1 = scan_info_df.iloc[0].to_dict()
                scan_2 = scan_info_df.iloc[1].to_dict()
                war_metadata = {
                    "scan_1": scan_1,
                    "scan_2": scan_2,
                    "war_title": scan_1.get('war_title') or scan_2.get('war_title'),
                }

        response = {
            "data": df.to_dict('records'),
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit
            }
        }

        if war_metadata:
            response["war_metadata"] = war_metadata

        return response
    except Exception as e:
        logger.error(f"Error getting governors: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if 'conn' in locals():
            conn.close()

@app.get("/api/governors/{governor_id}")
async def get_governor(governor_id: str):
    """Get detailed information about a specific governor"""
    try:
        governor = db.get_governor_by_id(governor_id)
        if not governor:
            raise HTTPException(status_code=404, detail="Governor not found")
        return governor
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting governor {governor_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/governors/{governor_id}/history")
async def get_governor_history(
    governor_id: str,
    days: Optional[int] = Query(30, ge=1, le=365)
):
    """Get historical data for a specific governor"""
    try:
        df = db.get_governor_history(governor_id, days=days)
        if df.empty:
            return {"data": [], "governor_id": governor_id}

        return {
            "data": df.to_dict('records'),
            "governor_id": governor_id
        }
    except Exception as e:
        logger.error(f"Error getting governor history for {governor_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/scans/{scan_id}/war-title")
async def update_war_title(scan_id: str, war_title: str = Query(..., description="War title to set for this scan")):
    """Update the war title for a specific scan"""
    try:
        conn = db.pool.get_connection()
        import pandas as pd

        # Check if scan exists
        check_query = "SELECT scan_id FROM scans WHERE scan_id = ?"
        check_df = pd.read_sql_query(check_query, conn, params=(scan_id,))
        if check_df.empty:
            raise HTTPException(status_code=404, detail="Scan not found")

        # Update war title
        update_query = "UPDATE scans SET war_title = ? WHERE scan_id = ?"
        conn.execute(update_query, (war_title, scan_id))
        conn.commit()

        # Invalidate cache
        db._cache.invalidate()

        return {"success": True, "scan_id": scan_id, "war_title": war_title}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating war title for scan {scan_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if 'conn' in locals():
            conn.close()

@app.get("/api/wars/list")
async def get_wars_list():
    """Get list of all wars (distinct war titles with their date ranges)"""
    try:
        conn = db.pool.get_connection()
        import pandas as pd

        query = """
            SELECT
                war_title,
                MIN(scan_date) as start_date,
                MAX(scan_date) as end_date,
                COUNT(*) as scan_count
            FROM scans
            WHERE war_title IS NOT NULL AND war_title != ''
            GROUP BY war_title
            ORDER BY MAX(scan_date) DESC
        """
        df = pd.read_sql_query(query, conn)
        return df.to_dict('records')
    except Exception as e:
        logger.error(f"Error getting wars list: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if 'conn' in locals():
            conn.close()

@app.get("/api/alliances", response_model=List[AllianceStats])
async def get_alliances():
    """Get alliance statistics"""
    try:
        df = db.get_alliance_statistics()
        if df.empty:
            return []

        return df.to_dict('records')
    except Exception as e:
        logger.error(f"Error getting alliance statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/trends")
async def get_kingdom_trends(days: int = Query(30, ge=1, le=365)):
    """Get kingdom trend data over time"""
    try:
        df = db.get_kingdom_trends(days=days)
        if df.empty:
            return {"data": []}

        return {
            "data": df.to_dict('records'),
            "period_days": days
        }
    except Exception as e:
        logger.error(f"Error getting kingdom trends: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/top/{metric}")
async def get_top_governors(
    metric: str,
    limit: int = Query(100, ge=1, le=500)
):
    """Get top governors by a specific metric"""
    try:
        allowed_metrics = ['power', 'killpoints', 't4t5_kills', 'dead', 'helps', 'rss_gathered', 'rss_assistance']
        if metric not in allowed_metrics:
            raise HTTPException(status_code=400, detail=f"Invalid metric. Allowed: {', '.join(allowed_metrics)}")

        df = db.get_top_governors(metric=metric, limit=limit)
        if df.empty:
            return {"data": [], "metric": metric}

        return {
            "data": df.to_dict('records'),
            "metric": metric,
            "count": len(df)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting top governors by {metric}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/updates")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket)
    try:
        # Send initial connection message
        await websocket.send_json({
            "type": "connection",
            "status": "connected",
            "timestamp": datetime.now().isoformat()
        })

        # Keep connection alive and listen for messages
        while True:
            try:
                # Wait for any client messages (ping/pong)
                data = await websocket.receive_text()
                # Echo back
                await websocket.send_json({
                    "type": "pong",
                    "timestamp": datetime.now().isoformat()
                })
            except WebSocketDisconnect:
                break
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                break
    finally:
        manager.disconnect(websocket)

# Serve static files and frontend
# Only mount static files if the dist directory exists
if DIST_DIR.exists():
    if ASSETS_DIR.exists():
        app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")
    logger.info(f"Serving frontend from {DIST_DIR}")
else:
    logger.warning(f"Frontend dist directory not found at {DIST_DIR}. Run 'npm run build' in webapp directory.")

# Catch-all route for frontend (must be last)
@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    """Serve the frontend application for any non-API routes"""
    if DIST_DIR.exists():
        index_file = DIST_DIR / "index.html"
        if index_file.exists():
            from fastapi.responses import FileResponse
            return FileResponse(str(index_file))
    
    # If no frontend files, return a simple message
    return {"message": "RokTracker API is running. Frontend not found. Build the webapp first."}

if __name__ == "__main__":
    # Run the server
    import os
    # Railway assigns the PORT environment variable
    port = int(os.getenv("PORT", 8080))
    host = "0.0.0.0"

    logger.info(f"Starting RokTracker Web Dashboard Backend on {host}:{port}")
    uvicorn.run(
        "webserver:app",
        host=host,
        port=port,
        reload=False,  # Disable reload in production
        log_level="info"
    )
