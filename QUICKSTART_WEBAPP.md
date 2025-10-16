# RokTracker Web Dashboard - Quick Start Guide

Get your web dashboard up and running in 5 minutes!

## Prerequisites

- ✅ RokTracker scanner already installed
- ✅ Python 3.12+ installed
- ✅ Node.js 18+ and npm installed
- ✅ At least one scan completed (so you have data to view)

## Step 1: Install Backend Dependencies

Open Command Prompt or PowerShell in the RokTracker directory:

```bash
pip install -r requirements_webapp.txt
```

This installs:
- FastAPI (web framework)
- Uvicorn (server)
- WebSockets support

## Step 2: Install Frontend Dependencies

```bash
cd webapp
npm install
```

This will take a few minutes to download all Node.js packages.

## Step 3: Start the Backend Server

Open a new terminal/command prompt in the RokTracker root directory:

### Windows:
```bash
start_webserver.bat
```

### Or manually:
```bash
python webserver.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8080
```

The backend API is now running! ✅

## Step 4: Start the Frontend Development Server

Open another terminal/command prompt:

```bash
cd webapp
npm run dev
```

You should see:
```
  VITE v5.x.x  ready in XXX ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
```

## Step 5: Open the Dashboard

Open your web browser and go to:

**http://localhost:3000**

You should see the RokTracker Dashboard! 🎉

## What You'll See

### Dashboard Page
- Total governors, average power, kill points
- Top 5 alliances
- Kingdom overview stats
- Latest scan information

### Navigation Menu (Left Sidebar)
- 🏠 **Dashboard** - Overview and quick stats
- 👥 **Governors** - Browse all governors with search/filter
- 🛡️ **Alliances** - Alliance rankings and statistics
- 📈 **Trends** - Historical charts and analysis
- 📋 **Scans** - List of all completed scans

## Testing Real-Time Updates

1. Keep the web dashboard open
2. Run a new scan with the desktop scanner
3. Watch the dashboard automatically update when the scan completes! ✨

## Common Issues

### "Cannot connect to API"

**Problem**: Backend server isn't running
**Solution**: Make sure `python webserver.py` is running in another terminal

### "No data showing"

**Problem**: No scans have been completed yet
**Solution**: Run at least one scan with the desktop scanner first

### "Port already in use"

**Problem**: Port 3000 or 8080 is already taken
**Solution**:
- For backend: Edit `webserver.py` and change port from 8080 to 8081
- For frontend: Edit `webapp/vite.config.ts` and change port from 3000 to 3001

### "Module not found" errors

**Problem**: Dependencies not installed correctly
**Solution**:
```bash
# Backend
pip install -r requirements_webapp.txt

# Frontend
cd webapp
rm -rf node_modules package-lock.json
npm install
```

## Features to Try

### 1. Search for Governors
- Go to **Governors** page
- Type a name in the search box
- Filter by alliance using the dropdown

### 2. View Governor History
- Click any governor in the table
- See their power and kill points over time
- View detailed statistics

### 3. Compare Alliances
- Go to **Alliances** page
- See rankings by total power
- Compare member counts and average stats

### 4. Analyze Trends
- Go to **Trends** page
- Select time range (7, 14, 30, 60, or 90 days)
- View kingdom-wide statistics over time

### 5. Toggle Theme
- Click the moon/sun icon in the top right
- Switch between dark and light mode

## Next Steps

### For Daily Use

**Option 1: Keep Both Running**
- Leave both terminals open while you work
- The dashboard will automatically update with new scans

**Option 2: Start Only When Needed**
- Stop servers with `Ctrl+C`
- Restart them whenever you want to view data

### For Production Use

Build the frontend for better performance:

```bash
cd webapp
npm run build
```

Then configure FastAPI to serve the built files (see `docs/WEBAPP.md` for details).

### Share on Your Network

Want others to access the dashboard?

1. Edit `webserver.py`, change:
```python
host="0.0.0.0"  # Instead of "127.0.0.1"
```

2. Find your computer's IP address:
```bash
# Windows
ipconfig

# Look for "IPv4 Address" (e.g., 192.168.1.100)
```

3. Others can access at: `http://YOUR_IP:8080`

## API Documentation

FastAPI provides auto-generated API docs:

- **Swagger UI**: http://localhost:8080/docs
- **ReDoc**: http://localhost:8080/redoc

Try out API endpoints directly in your browser!

## Performance Tips

- The dashboard auto-refreshes every 30 seconds
- Large datasets use pagination (50 items per page)
- Charts only load when you view their pages
- WebSocket keeps you updated in real-time

## Getting Help

1. **Check the logs**: Look at the terminal running the backend for error messages
2. **Browser console**: Press F12 and check the Console tab for frontend errors
3. **API health**: Visit http://localhost:8080/api/health to check if backend is working
4. **Full documentation**: See `docs/WEBAPP.md` for complete details

## Stopping the Servers

To stop the servers:

1. Go to each terminal window
2. Press `Ctrl+C`
3. Wait for the server to shut down gracefully

## Summary

You now have:
- ✅ A modern web dashboard for your RokTracker data
- ✅ Real-time updates when new scans complete
- ✅ Beautiful visualizations and charts
- ✅ Fast search and filtering capabilities
- ✅ Mobile-responsive design

Enjoy your new RokTracker Web Dashboard! 🚀

---

**Need more help?** See the full documentation in `docs/WEBAPP.md`
