# RokTracker Web Dashboard - Architecture

## System Overview

```
┌──────────────────────────────────────────────────────────────────┐
│                         USER'S BROWSER                           │
│                      (Any Device/Platform)                       │
└────────────────────────────┬─────────────────────────────────────┘
                             │ HTTP/HTTPS
                             │ WebSocket
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│                    REACT FRONTEND (SPA)                          │
│                     Port 3000 (Dev)                              │
├──────────────────────────────────────────────────────────────────┤
│  Components:                                                      │
│  • Dashboard Page         • Governors Table                      │
│  • Governor Profile       • Alliances Page                       │
│  • Trends Charts         • Scans History                         │
│                                                                   │
│  Features:                                                        │
│  • React Query (caching)  • Real-time updates                    │
│  • Recharts (viz)         • Dark/Light theme                     │
│  • Responsive design      • Search/Filter/Sort                   │
└────────────────────────────┬─────────────────────────────────────┘
                             │ REST API
                             │ WebSocket
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│                  FASTAPI BACKEND SERVER                          │
│                       Port 8080                                  │
├──────────────────────────────────────────────────────────────────┤
│  Endpoints:                                                       │
│  • /api/dashboard/summary    • /api/governors                    │
│  • /api/alliances            • /api/trends                       │
│  • /api/scans/list          • /ws/updates                        │
│                                                                   │
│  Features:                                                        │
│  • Connection pooling       • Background tasks                   │
│  • WebSocket broadcasting   • Auto-generated docs                │
│  • CORS support            • Error handling                      │
└────────────────────────────┬─────────────────────────────────────┘
                             │ SQL Queries
                             │ Connection Pool
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│                   SQLITE DATABASE                                │
│                  historical_data.db                              │
├──────────────────────────────────────────────────────────────────┤
│  Tables:                                                          │
│  • scans (metadata)                                              │
│  • governor_data (all stats)                                     │
│                                                                   │
│  Features:                                                        │
│  • WAL mode (concurrent access)                                  │
│  • Optimized indexes                                             │
│  • Connection pooling                                            │
└────────────────────────────┬─────────────────────────────────────┘
                             │ Writes
                             │ (from scanner)
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│                    DESKTOP SCANNER                               │
│                    (main.py / PyWebView)                         │
├──────────────────────────────────────────────────────────────────┤
│  • Scans RoK game via ADB                                        │
│  • OCR processing                                                │
│  • Saves to historical_data.db                                   │
│  • Independent from web dashboard                                │
└──────────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Scan Completion Flow

```
Desktop Scanner
    │
    │ 1. Complete scan
    ▼
db.save_scan_data()
    │
    │ 2. Write to database
    ▼
historical_data.db
    │
    │ 3. Background task detects (every 10s)
    ▼
WebSocket Manager
    │
    │ 4. Broadcast event
    ▼
All Connected Clients
    │
    │ 5. Invalidate cache
    ▼
React Query
    │
    │ 6. Refetch data
    ▼
API Endpoints
    │
    │ 7. Query database
    ▼
UI Update
    │
    └─→ User sees new data!
```

### 2. User Request Flow

```
User clicks "Governors"
    │
    ▼
React Router navigates
    │
    ▼
Governors component mounts
    │
    ▼
React Query checks cache
    │
    ├─→ Cache HIT (< 30s old)
    │   └─→ Return cached data
    │
    └─→ Cache MISS
        │
        ▼
    API Request: GET /api/governors
        │
        ▼
    FastAPI endpoint
        │
        ▼
    Database query
        │
        ▼
    Return JSON
        │
        ▼
    React Query caches
        │
        ▼
    Component renders
```

### 3. Real-Time Update Flow

```
WebSocket Connection
    │
    │ (Persistent connection)
    ▼
Browser receives message
    │
    │ { type: "new_scan", data: {...} }
    ▼
wsService.notifyListeners()
    │
    ▼
React component callback
    │
    ▼
queryClient.invalidateQueries()
    │
    ▼
All queries refetch
    │
    ▼
UI updates automatically
```

## Component Architecture

### Frontend Components

```
App.tsx
├── Router
│   ├── Layout.tsx
│   │   ├── Navbar
│   │   │   ├── Logo
│   │   │   └── Theme Toggle
│   │   └── Sidebar
│   │       ├── Dashboard Link
│   │       ├── Governors Link
│   │       ├── Alliances Link
│   │       ├── Trends Link
│   │       └── Scans Link
│   │
│   └── Routes
│       ├── Dashboard.tsx
│       │   ├── StatCard (x4)
│       │   ├── Top Alliances Table
│       │   └── Overview Cards
│       │
│       ├── Governors.tsx
│       │   ├── Search Bar
│       │   ├── Alliance Filter
│       │   ├── Data Table
│       │   └── Pagination
│       │
│       ├── GovernorProfile.tsx
│       │   ├── Header with Avatar
│       │   ├── Stats Grid
│       │   ├── Power Chart
│       │   └── KP Chart
│       │
│       ├── Alliances.tsx
│       │   ├── Summary Stats
│       │   ├── Search Bar
│       │   └── Alliance Cards Grid
│       │
│       ├── Trends.tsx
│       │   ├── Time Range Selector
│       │   ├── Power Chart
│       │   ├── KP Chart
│       │   ├── Governors Chart
│       │   └── T4T5 Chart
│       │
│       └── Scans.tsx
│           ├── Total Scans Stat
│           └── Scan Cards List
│
└── Services
    ├── api.ts (REST API)
    └── wsService (WebSocket)
```

### Backend Structure

```
webserver.py
├── FastAPI App
│   ├── CORS Middleware
│   └── Routes
│
├── API Endpoints
│   ├── Health Check
│   ├── Dashboard
│   ├── Scans
│   ├── Governors
│   ├── Alliances
│   └── Trends
│
├── WebSocket
│   ├── Connection Manager
│   └── Broadcast Handler
│
├── Background Tasks
│   └── check_for_updates()
│       └── (runs every 10s)
│
└── Database
    └── HistoricalDatabase
        └── (existing class)
```

## Technology Stack Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        FRONTEND                              │
├─────────────────────────────────────────────────────────────┤
│  Framework:     React 18 + TypeScript                       │
│  Build Tool:    Vite                                        │
│  Styling:       TailwindCSS + DaisyUI                       │
│  State:         React Query                                 │
│  Routing:       React Router                                │
│  Charts:        Recharts                                    │
│  HTTP:          Axios                                       │
└─────────────────────────────────────────────────────────────┘
                          ↕
┌─────────────────────────────────────────────────────────────┐
│                        BACKEND                               │
├─────────────────────────────────────────────────────────────┤
│  Framework:     FastAPI                                      │
│  Server:        Uvicorn (ASGI)                              │
│  Validation:    Pydantic                                    │
│  Data:          Pandas                                      │
│  WebSocket:     FastAPI WebSockets                          │
└─────────────────────────────────────────────────────────────┘
                          ↕
┌─────────────────────────────────────────────────────────────┐
│                       DATABASE                               │
├─────────────────────────────────────────────────────────────┤
│  Type:          SQLite3                                      │
│  Mode:          WAL (Write-Ahead Logging)                   │
│  Pool:          Custom ConnectionPool                       │
│  Cache:         Thread-local caching                        │
└─────────────────────────────────────────────────────────────┘
```

## Deployment Options

### Option 1: Development (Separate Servers)

```
Terminal 1: python webserver.py (Port 8080)
Terminal 2: npm run dev (Port 3000)

User accesses: http://localhost:3000
Vite proxies /api to http://localhost:8080
```

### Option 2: Production (Single Server)

```
1. npm run build (creates webapp/dist/)
2. FastAPI serves static files from dist/
3. python webserver.py (Port 8080)

User accesses: http://localhost:8080
All requests handled by FastAPI
```

### Option 3: Docker Container

```
FROM python:3.12
COPY . /app
RUN pip install -r requirements_webapp.txt
RUN cd webapp && npm install && npm run build
EXPOSE 8080
CMD ["python", "webserver.py"]

User accesses: http://container-ip:8080
```

### Option 4: Reverse Proxy (Production)

```
nginx (Port 80/443)
    ├─→ / → React SPA (static files)
    ├─→ /api → FastAPI (Port 8080)
    └─→ /ws → WebSocket (Port 8080)

User accesses: https://roktracker.example.com
```

## Network Communication

### HTTP/REST API

```
Client                  Server
   │                      │
   ├─ GET /api/governors ─┤
   │                      │
   │  ┌─ Query database   │
   │  └─ Format response  │
   │                      │
   │◄─ JSON response ─────┤
   │                      │
```

### WebSocket

```
Client                  Server
   │                      │
   ├─ CONNECT /ws/updates┤
   │◄─ Connected ─────────┤
   │                      │
   │        [...]         │
   │                      │
   │  Database changed!   │
   │◄─ new_scan event ────┤
   │                      │
   ├─ Invalidate cache    │
   │                      │
   ├─ GET /api/scans ─────┤
   │◄─ New data ──────────┤
   │                      │
```

## Security Layers

### Current (Development)

```
Browser → HTTP → FastAPI → Database
         [No Auth] [CORS *]
```

### Recommended (Production)

```
Browser → HTTPS → nginx → FastAPI → Database
         [SSL]    [Proxy]  [JWT]    [Pool]
```

Additional security:
- API rate limiting
- Request validation
- CORS restrictions
- Authentication tokens
- Encrypted connections
- Input sanitization

## Performance Optimizations

### Database Level
```
SQLite Database
├─ WAL mode (concurrent reads/writes)
├─ Optimized indexes
├─ Connection pooling
└─ Query result caching
```

### Backend Level
```
FastAPI Server
├─ Async request handling
├─ Connection pool reuse
├─ Background task scheduling
└─ Efficient JSON serialization
```

### Frontend Level
```
React App
├─ React Query caching (30s)
├─ Lazy loading components
├─ Pagination (50 items/page)
├─ Memoized calculations
└─ Virtualized lists (future)
```

## Scaling Considerations

### Horizontal Scaling

```
Load Balancer
    ├─→ FastAPI Instance 1
    ├─→ FastAPI Instance 2
    └─→ FastAPI Instance 3
         │
         └─→ Shared Database
```

### Vertical Scaling

```
Single Server
├─ More CPU cores → Better async handling
├─ More RAM → Larger cache
└─ SSD → Faster database queries
```

### Caching Layer (Future)

```
Browser → FastAPI → Redis Cache → Database
                    [Hot data]    [Cold data]
```

## Monitoring Points

```
Frontend
├─ React Query DevTools
├─ Browser Network Tab
└─ Console Errors

Backend
├─ Uvicorn Logs
├─ Request/Response Times
└─ Database Query Times

Database
├─ Connection Pool Usage
├─ Query Execution Times
└─ Cache Hit Rate

System
├─ CPU Usage
├─ Memory Usage
└─ Disk I/O
```

---

**This architecture is designed to be:**
- ✅ Simple to deploy
- ✅ Easy to understand
- ✅ Scalable when needed
- ✅ Maintainable
- ✅ Performant

For implementation details, see `docs/WEBAPP.md`
