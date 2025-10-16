# RokTracker Web Dashboard

A modern, responsive web dashboard for viewing and analyzing RokTracker scan data in real-time.

## Overview

The RokTracker Web Dashboard is a standalone web application that automatically displays scan data from your RokTracker scanner. It runs independently of the desktop scanner and provides a beautiful, mobile-friendly interface for viewing kingdom statistics, governor data, alliance rankings, and historical trends.

## Features

### 🚀 Core Features

- **Real-time Updates**: Automatically refreshes when new scans are completed via WebSocket
- **Modern UI**: Beautiful, responsive design using React + TailwindCSS + DaisyUI
- **Fast Performance**: Optimized queries with caching and pagination
- **Mobile-Friendly**: Works perfectly on phones, tablets, and desktops
- **Dark/Light Mode**: Toggle between themes for comfortable viewing

### 📊 Dashboard Pages

1. **Dashboard** - Overview with key statistics and quick links
   - Total governors, average power, kill points
   - Top alliances by power
   - Kingdom overview stats
   - Recent scan information

2. **Governors** - Browse all governors with advanced features
   - Sortable columns (power, kill points, T4/T5 kills)
   - Search by name or ID
   - Filter by alliance
   - Pagination for large datasets
   - Click to view detailed governor profiles

3. **Governor Profile** - Detailed individual governor information
   - Complete statistics (power, kills, deaths, helps, resources)
   - Historical charts showing growth over time
   - Power and kill points trends

4. **Alliances** - Alliance rankings and statistics
   - Total members and power
   - Average power per member
   - T4/T5 kill statistics
   - Search functionality

5. **Trends** - Kingdom-wide trend analysis
   - Average power over time
   - Average kill points trends
   - Active governors count
   - Total T4/T5 kills trends
   - Configurable time ranges (7, 14, 30, 60, 90 days)

6. **Scans** - History of all completed scans
   - Scan dates and times
   - Number of governors scanned
   - Scan IDs for reference

## Architecture

```
┌─────────────────────────────────────────────┐
│           Users (Browser)                   │
└──────────────────┬──────────────────────────┘
                   │ HTTP/WebSocket
                   ▼
┌─────────────────────────────────────────────┐
│     React Frontend (Port 3000 - Dev)        │
│     - React 18 + TypeScript                 │
│     - TailwindCSS + DaisyUI                 │
│     - React Query (data fetching)           │
│     - Recharts (visualizations)             │
└──────────────────┬──────────────────────────┘
                   │ REST API + WebSocket
                   ▼
┌─────────────────────────────────────────────┐
│     FastAPI Backend (Port 8080)             │
│     - REST API endpoints                    │
│     - WebSocket for real-time updates       │
│     - Connection pooling                    │
└──────────────────┬──────────────────────────┘
                   │ SQL Queries
                   ▼
┌─────────────────────────────────────────────┐
│     SQLite Database                         │
│     - historical_data.db                    │
│     - Shared with desktop scanner           │
└─────────────────────────────────────────────┘
```

## Installation

### Prerequisites

- Python 3.12+
- Node.js 18+ and npm/yarn
- RokTracker scanner already installed

### Step 1: Install Backend Dependencies

```bash
# Navigate to RokTracker directory
cd d:\RokTracker

# Install web server dependencies
pip install -r requirements_webapp.txt
```

### Step 2: Install Frontend Dependencies

```bash
# Navigate to webapp directory
cd webapp

# Install Node.js packages
npm install
# or
yarn install
```

## Running the Application

### Development Mode

#### Option 1: Run Both Servers Separately

**Terminal 1 - Backend:**
```bash
# From RokTracker root directory
python webserver.py
```
The API will be available at `http://localhost:8080`

**Terminal 2 - Frontend:**
```bash
# From webapp directory
cd webapp
npm run dev
# or
yarn dev
```
The dashboard will be available at `http://localhost:3000`

#### Option 2: Use Startup Script (Windows)

```bash
# Double-click or run from command prompt
start_webserver.bat
```

Then in a separate terminal:
```bash
cd webapp
npm run dev
```

### Production Mode

#### Step 1: Build Frontend

```bash
cd webapp
npm run build
# or
yarn build
```

This creates optimized production files in `webapp/dist/`

#### Step 2: Serve with FastAPI

Modify `webserver.py` to serve the built frontend (optional - add static file serving):

```python
from fastapi.staticfiles import StaticFiles

app.mount("/", StaticFiles(directory="webapp/dist", html=True), name="frontend")
```

Then run:
```bash
python webserver.py
```

Access the dashboard at `http://localhost:8080`

## Configuration

### Backend Configuration

Edit `webserver.py` to change settings:

```python
# Change server host/port
uvicorn.run(
    "webserver:app",
    host="0.0.0.0",  # Listen on all interfaces
    port=8080,       # Change port here
    reload=True,
)
```

### Frontend Configuration

Create `webapp/.env` for environment variables:

```env
VITE_API_URL=http://localhost:8080
```

### Database Location

The web dashboard automatically uses the same database as the desktop scanner:
- Default location: `d:\RokTracker\historical_data.db`
- Configured in: `roktracker\utils\database.py`

## API Documentation

### Auto-Generated API Docs

FastAPI provides interactive API documentation:

- **Swagger UI**: `http://localhost:8080/docs`
- **ReDoc**: `http://localhost:8080/redoc`

### Key Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/dashboard/summary` | GET | Dashboard summary stats |
| `/api/scans/latest` | GET | Latest scan data |
| `/api/scans/list` | GET | All scans list |
| `/api/governors` | GET | Paginated governors with filters |
| `/api/governors/{id}` | GET | Individual governor details |
| `/api/governors/{id}/history` | GET | Governor historical data |
| `/api/alliances` | GET | Alliance statistics |
| `/api/trends` | GET | Kingdom trend data |
| `/api/top/{metric}` | GET | Top governors by metric |
| `/ws/updates` | WebSocket | Real-time updates |

### Query Parameters

**Governors Endpoint** (`/api/governors`):
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 50, max: 500)
- `sort_by`: Sort field (power, killpoints, t4t5_kills, name)
- `order`: Sort order (asc, desc)
- `alliance`: Filter by alliance name
- `search`: Search by name or ID

**Example:**
```
GET /api/governors?page=1&limit=50&sort_by=power&order=desc&alliance=ABC
```

## How It Works

### Automatic Data Updates

1. **Desktop Scanner** runs and saves data to `historical_data.db`
2. **Background Task** in webserver.py checks for new scans every 10 seconds
3. **WebSocket** broadcasts notifications to connected clients
4. **React Frontend** receives notification and automatically refetches data
5. **UI Updates** instantly with new information

### Data Flow

```
Scanner Completes
      ↓
Saves to Database
      ↓
Background Task Detects Change
      ↓
WebSocket Notification Sent
      ↓
React Query Invalidates Cache
      ↓
New Data Fetched via API
      ↓
UI Updates Automatically
```

## Troubleshooting

### Backend Issues

**Problem**: `ModuleNotFoundError: No module named 'fastapi'`
**Solution**: Install dependencies:
```bash
pip install -r requirements_webapp.txt
```

**Problem**: `Database locked` error
**Solution**: SQLite uses WAL mode for concurrent access. This should not happen, but if it does:
- Close the desktop scanner
- Restart the web server

**Problem**: Port 8080 already in use
**Solution**: Change the port in `webserver.py`:
```python
uvicorn.run("webserver:app", port=8081)
```

### Frontend Issues

**Problem**: `Cannot connect to API`
**Solution**:
1. Ensure backend is running at `http://localhost:8080`
2. Check browser console for CORS errors
3. Verify `VITE_API_URL` in `.env` is correct

**Problem**: `npm install` fails
**Solution**:
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and package-lock.json
rm -rf node_modules package-lock.json

# Reinstall
npm install
```

**Problem**: Data not updating
**Solution**:
1. Check WebSocket connection in browser DevTools (Network tab)
2. Ensure auto-refresh interval is set (30 seconds default)
3. Manually click refresh button

### Data Issues

**Problem**: No data showing
**Solution**:
1. Run a scan using the desktop scanner first
2. Verify `historical_data.db` exists and has data
3. Check API endpoint: `http://localhost:8080/api/scans/list`

**Problem**: Old data showing
**Solution**:
- Browser cache: Hard refresh (Ctrl+F5)
- React Query cache: Wait 30 seconds or refresh page

## Performance

### Optimization Tips

1. **Database Indexes**: Already optimized in the existing database schema
2. **Query Caching**: React Query caches data for 30 seconds
3. **Pagination**: Governors page uses pagination (50 items/page)
4. **Lazy Loading**: Charts only load when visible
5. **Connection Pooling**: Database connections are pooled and reused

### Recommended Hardware

- **Minimum**: 2GB RAM, Dual-core CPU
- **Recommended**: 4GB+ RAM, Quad-core CPU
- **Database**: SSD recommended for faster queries

## Security

### Production Checklist

- [ ] Change `allow_origins=["*"]` to specific domains in CORS settings
- [ ] Use environment variables for sensitive config
- [ ] Enable HTTPS with reverse proxy (nginx/Caddy)
- [ ] Set `reload=False` in production
- [ ] Use a production WSGI server (gunicorn) instead of uvicorn dev mode
- [ ] Implement rate limiting for API endpoints
- [ ] Add authentication if exposing to internet

### Network Access

**Local Network Only** (Default):
```python
uvicorn.run("webserver:app", host="127.0.0.1", port=8080)
```

**All Network Interfaces** (LAN access):
```python
uvicorn.run("webserver:app", host="0.0.0.0", port=8080)
```

## Deployment

### Docker Deployment (Optional)

Create `Dockerfile`:
```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements_webapp.txt .
RUN pip install --no-cache-dir -r requirements_webapp.txt

COPY webserver.py .
COPY roktracker/ roktracker/
COPY historical_data.db .

EXPOSE 8080

CMD ["python", "webserver.py"]
```

Build and run:
```bash
docker build -t roktracker-web .
docker run -p 8080:8080 -v $(pwd)/historical_data.db:/app/historical_data.db roktracker-web
```

### Reverse Proxy (nginx)

```nginx
server {
    listen 80;
    server_name roktracker.local;

    location / {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /ws {
        proxy_pass http://localhost:8080/ws;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

## Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation
- **pandas** - Data manipulation
- **SQLite** - Database (via existing HistoricalDatabase class)

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool
- **TailwindCSS** - Utility-first CSS
- **DaisyUI** - Component library
- **React Query** - Data fetching & caching
- **Recharts** - Data visualization
- **React Router** - Client-side routing
- **Axios** - HTTP client

## Contributing

To add new features:

1. **Backend**: Add endpoints in `webserver.py`
2. **Frontend**: Create components in `webapp/src/components/` or pages in `webapp/src/pages/`
3. **API Service**: Add API functions in `webapp/src/services/api.ts`
4. **Types**: Define TypeScript interfaces in API service file

## Support

For issues or questions:
1. Check this documentation
2. Review API docs at `http://localhost:8080/docs`
3. Check browser console for errors
4. Check server logs in terminal

## Future Enhancements

Potential features for future versions:
- [ ] Export data to Excel/CSV from web interface
- [ ] Compare two scans side-by-side
- [ ] Advanced filtering and search
- [ ] User authentication and multi-user support
- [ ] Email/Discord notifications for new scans
- [ ] Custom dashboard widgets
- [ ] Governor notes and tagging system
- [ ] Alliance comparison tools
- [ ] Mobile app (React Native)

## License

Same license as RokTracker main application.

---

**Last Updated**: 2025-10-15
**Version**: 1.0.0
