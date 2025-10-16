# RokTracker Web Dashboard - Troubleshooting Guide

Complete guide to solving common issues with the RokTracker Web Dashboard.

## Table of Contents

1. [Installation Issues](#installation-issues)
2. [Backend Issues](#backend-issues)
3. [Frontend Issues](#frontend-issues)
4. [Database Issues](#database-issues)
5. [Network Issues](#network-issues)
6. [Performance Issues](#performance-issues)
7. [Data Issues](#data-issues)
8. [Browser Issues](#browser-issues)

---

## Installation Issues

### Python not found

**Error:** `'python' is not recognized as an internal or external command`

**Solution:**
1. Install Python 3.12+ from https://python.org
2. During installation, check "Add Python to PATH"
3. Restart your terminal/command prompt
4. Verify: `python --version`

### Node.js not found

**Error:** `'node' is not recognized as an internal or external command`

**Solution:**
1. Install Node.js 18+ from https://nodejs.org
2. Download the LTS version
3. Restart your terminal/command prompt
4. Verify: `node --version` and `npm --version`

### pip install fails

**Error:** `ERROR: Could not find a version that satisfies the requirement...`

**Solution:**
```bash
# Update pip
python -m pip install --upgrade pip

# Try installing again
pip install -r requirements_webapp.txt

# If still fails, install packages individually:
pip install fastapi
pip install uvicorn[standard]
pip install websockets
```

### npm install fails

**Error:** Various npm errors during installation

**Solution:**
```bash
# Clear npm cache
npm cache clean --force

# Remove node_modules and package-lock.json
cd webapp
rm -rf node_modules package-lock.json

# Try again
npm install

# If still fails, try with legacy peer deps:
npm install --legacy-peer-deps
```

### Permission denied errors

**Error:** `Permission denied` or `EACCES`

**Solution (Windows):**
- Run Command Prompt as Administrator
- Or install to a user directory

**Solution (Linux/Mac):**
```bash
# Use virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
.\venv\Scripts\activate   # Windows

# Then install
pip install -r requirements_webapp.txt
```

---

## Backend Issues

### Cannot start backend server

**Error:** `Address already in use` or port 8080 taken

**Solution 1:** Find and kill the process using port 8080
```bash
# Windows
netstat -ano | findstr :8080
taskkill /PID <PID_NUMBER> /F

# Linux/Mac
lsof -i :8080
kill -9 <PID>
```

**Solution 2:** Change the port
Edit `webserver.py`:
```python
uvicorn.run("webserver:app", port=8081)  # Change to 8081
```

### ModuleNotFoundError

**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Solution:**
```bash
# Make sure you're in the right directory
cd d:\RokTracker

# Install dependencies
pip install -r requirements_webapp.txt

# If using virtual environment, activate it first
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

### Database file not found

**Error:** `No such file or directory: 'historical_data.db'`

**Solution:**
1. Run at least one scan with the desktop scanner first
2. Verify the database file exists: `ls historical_data.db`
3. Check the database path in code is correct
4. Make sure you're running from the RokTracker root directory

### Backend crashes immediately

**Error:** Server starts then immediately crashes

**Solution:**
1. Check the terminal for error messages
2. Look at the log file: `main-scanner-web.log`
3. Common causes:
   - Database corruption → Delete `historical_data.db-wal` and restart
   - Port already in use → Change port
   - Missing dependencies → Reinstall requirements

### Health check fails

**Error:** `/api/health` returns 500 error

**Solution:**
```bash
# Check if database exists
ls historical_data.db

# Test database connection manually
python
>>> from roktracker.utils.database import HistoricalDatabase
>>> db = HistoricalDatabase()
>>> db.get_latest_scan()

# If error, database might be corrupted
# Backup and try to repair:
sqlite3 historical_data.db "PRAGMA integrity_check;"
```

---

## Frontend Issues

### Cannot connect to API

**Error:** `Network Error` or `Failed to fetch` in browser console

**Solution:**
1. **Verify backend is running:**
   ```bash
   # Check if backend is running
   curl http://localhost:8080/api/health
   # Or open in browser: http://localhost:8080/docs
   ```

2. **Check frontend proxy configuration:**
   Edit `webapp/vite.config.ts`:
   ```typescript
   server: {
     proxy: {
       '/api': 'http://localhost:8080',
     }
   }
   ```

3. **CORS issue:**
   Verify backend allows frontend origin in `webserver.py`:
   ```python
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["http://localhost:3000"],
   )
   ```

### Frontend won't start

**Error:** Various Vite/React errors

**Solution:**
```bash
# Navigate to webapp directory
cd webapp

# Remove node_modules
rm -rf node_modules package-lock.json

# Reinstall
npm install

# Try starting
npm run dev

# If still fails, check Node version
node --version  # Should be 18+
```

### Port 3000 already in use

**Error:** `Port 3000 is in use`

**Solution:**
Edit `webapp/vite.config.ts`:
```typescript
export default defineConfig({
  server: {
    port: 3001,  // Change to any available port
  },
})
```

### Build fails

**Error:** Build fails with TypeScript errors

**Solution:**
```bash
cd webapp

# Check for TypeScript errors
npx tsc --noEmit

# Fix errors shown
# Common issues:
# - Missing type definitions
# - Incorrect imports
# - Type mismatches

# If too many errors, temporarily disable strict mode
# Edit tsconfig.json: "strict": false
```

### Charts not rendering

**Error:** Charts show blank or crash

**Solution:**
1. **Check data format:**
   - Charts need array data
   - Numbers must be numeric, not strings
   - Check browser console for errors

2. **Install chart dependencies:**
   ```bash
   cd webapp
   npm install recharts
   ```

3. **Verify data is loading:**
   - Open browser DevTools → Network tab
   - Check API responses contain data
   - Look for JavaScript errors in Console

### Theme toggle not working

**Error:** Theme doesn't change when clicking toggle

**Solution:**
1. Check browser console for errors
2. Verify DaisyUI is installed:
   ```bash
   cd webapp
   npm install daisyui
   ```
3. Check `tailwind.config.js` includes DaisyUI plugin
4. Clear browser cache (Ctrl+Shift+Delete)
5. Hard refresh (Ctrl+F5)

---

## Database Issues

### Database locked

**Error:** `database is locked`

**Solution:**
1. **Close desktop scanner** if running
2. **Check for stale lock files:**
   ```bash
   # Delete WAL files (backup first!)
   del historical_data.db-shm
   del historical_data.db-wal
   ```
3. **Restart backend server**
4. **Enable WAL mode** (should be automatic):
   ```bash
   sqlite3 historical_data.db "PRAGMA journal_mode=WAL;"
   ```

### No data showing

**Error:** API returns empty arrays `[]`

**Solution:**
1. **Run a scan first:**
   - Use the desktop scanner to complete at least one scan
   - Verify files appear in `scans_kingdom/` or similar folders

2. **Check database has data:**
   ```bash
   sqlite3 historical_data.db "SELECT COUNT(*) FROM scans;"
   sqlite3 historical_data.db "SELECT COUNT(*) FROM governor_data;"
   ```

3. **Verify API endpoint:**
   - Open http://localhost:8080/api/scans/list
   - Should show list of scans
   - If empty, database has no data

### Old data showing

**Error:** Scan completed but dashboard shows old data

**Solution:**
1. **Wait 30 seconds** (cache timeout)
2. **Manual refresh:**
   - Click refresh button in dashboard
   - Or hard refresh browser (Ctrl+F5)
3. **Check WebSocket connection:**
   - Open DevTools → Network → WS
   - Should see WebSocket connection
   - If not connected, restart backend
4. **Verify scan saved:**
   ```bash
   sqlite3 historical_data.db "SELECT * FROM scans ORDER BY scan_date DESC LIMIT 1;"
   ```

### Database corruption

**Error:** `database disk image is malformed`

**Solution:**
1. **Backup immediately:**
   ```bash
   copy historical_data.db historical_data.db.backup
   ```

2. **Try to recover:**
   ```bash
   sqlite3 historical_data.db ".dump" | sqlite3 historical_data_new.db
   del historical_data.db
   rename historical_data_new.db historical_data.db
   ```

3. **If recovery fails:**
   - Restore from backup if available
   - Or delete database and re-scan
   - Database will be recreated automatically

---

## Network Issues

### Cannot access from other devices

**Error:** Dashboard works on host but not from other computers

**Solution:**
1. **Change backend host to 0.0.0.0:**
   Edit `webserver.py`:
   ```python
   uvicorn.run("webserver:app", host="0.0.0.0", port=8080)
   ```

2. **Find your IP address:**
   ```bash
   # Windows
   ipconfig

   # Linux/Mac
   ifconfig  # or: ip addr show
   ```

3. **Access from other device:**
   - Use `http://YOUR_IP:8080` from other computers
   - Example: `http://192.168.1.100:8080`

4. **Check firewall:**
   - Windows: Allow port 8080 through firewall
   - Run as admin: `netsh advfirewall firewall add rule name="RokTracker" dir=in action=allow protocol=TCP localport=8080`

### WebSocket connection fails

**Error:** Real-time updates don't work

**Solution:**
1. **Check WebSocket connection in browser:**
   - DevTools → Network → WS tab
   - Should see `/ws/updates` connection

2. **Verify backend WebSocket endpoint:**
   ```python
   # Should be in webserver.py
   @app.websocket("/ws/updates")
   ```

3. **Check for proxy issues:**
   - Some proxies block WebSocket
   - Try direct connection without proxy
   - Edit `webapp/vite.config.ts` to ensure WebSocket proxy is configured

4. **Test WebSocket manually:**
   ```javascript
   // Open browser console and run:
   const ws = new WebSocket('ws://localhost:8080/ws/updates');
   ws.onopen = () => console.log('Connected!');
   ws.onmessage = (e) => console.log('Message:', e.data);
   ```

### Slow API responses

**Error:** Dashboard takes long to load

**Solution:**
1. **Check database size:**
   ```bash
   # If database is very large (>500MB), consider:
   # - Archiving old scans
   # - Adding more indexes
   # - Increasing pagination
   ```

2. **Monitor query performance:**
   - Check terminal logs for slow queries
   - Add indexes if needed
   - Optimize queries in `webserver.py`

3. **Increase connection pool:**
   Edit `roktracker/utils/database.py`:
   ```python
   ConnectionPool(db_path, max_connections=10)  # Increase from 5
   ```

---

## Performance Issues

### High CPU usage

**Error:** Backend or frontend using too much CPU

**Backend Solution:**
```python
# Reduce check interval in webserver.py
await asyncio.sleep(30)  # Change from 10 to 30 seconds
```

**Frontend Solution:**
```typescript
// Increase cache time in main.tsx
staleTime: 60000,  # Change from 30000 to 60000 (60s)
```

### High memory usage

**Error:** Application uses too much RAM

**Solution:**
1. **Limit query results:**
   - Reduce pagination size
   - Limit historical data range
   - Clear old cache entries

2. **Restart periodically:**
   - Long-running processes may accumulate memory
   - Restart daily or weekly

3. **Check for memory leaks:**
   - Use browser DevTools → Memory tab
   - Look for increasing memory usage
   - Check console for warnings

### Slow page loads

**Error:** Pages take long to render

**Solution:**
1. **Enable React Query DevTools:**
   ```typescript
   // See what queries are slow
   // Add to App.tsx:
   import { ReactQueryDevtools } from '@tanstack/react-query-devtools'
   ```

2. **Optimize components:**
   - Use React.memo() for expensive components
   - Implement virtual scrolling for long lists
   - Lazy load images and charts

3. **Reduce data fetched:**
   - Decrease page size from 50 to 25
   - Limit historical data range
   - Add server-side pagination

---

## Data Issues

### Incorrect numbers

**Error:** Numbers shown don't match scanner output

**Solution:**
1. **Check data format:**
   - Numbers should be integers in database
   - Verify API returns correct types
   - Check formatting functions

2. **Verify database data:**
   ```bash
   sqlite3 historical_data.db
   SELECT name, power, killpoints FROM governor_data LIMIT 5;
   ```

3. **Clear cache:**
   - Browser: Ctrl+Shift+Delete
   - React Query: Refresh page
   - Backend: Restart server

### Missing governors

**Error:** Some governors don't appear in list

**Solution:**
1. **Check filters:**
   - Remove alliance filter
   - Clear search term
   - Reset sort order

2. **Check pagination:**
   - Try different pages
   - Increase items per page

3. **Verify in database:**
   ```bash
   sqlite3 historical_data.db "SELECT COUNT(*) FROM governor_data WHERE scan_id = (SELECT scan_id FROM scans ORDER BY scan_date DESC LIMIT 1);"
   ```

### Charts not updating

**Error:** Charts show old data after new scan

**Solution:**
1. **Force refresh:**
   - Click refresh button
   - Or hard refresh (Ctrl+F5)

2. **Check API response:**
   - DevTools → Network → `/api/trends`
   - Verify data is current

3. **Clear React Query cache:**
   ```typescript
   // In browser console:
   window.location.reload()
   ```

---

## Browser Issues

### Works in Chrome but not Firefox/Safari

**Error:** Browser-specific rendering issues

**Solution:**
1. **Check browser console for errors**
2. **Update browser to latest version**
3. **Disable browser extensions temporarily**
4. **Try incognito/private mode**
5. **Clear browser cache and cookies**

### Mobile view broken

**Error:** Layout issues on mobile devices

**Solution:**
1. **Check responsive design:**
   - Open DevTools (F12)
   - Toggle device toolbar (Ctrl+Shift+M)
   - Test different screen sizes

2. **Verify TailwindCSS classes:**
   - Should use responsive prefixes (sm:, md:, lg:)
   - Check `tailwind.config.js` is correct

3. **Test on actual device:**
   - Desktop browser emulation may differ from real device

### Dark mode not working properly

**Error:** Some elements stay light/dark

**Solution:**
1. **Check DaisyUI theme:**
   - Verify `data-theme` attribute on `<html>` element
   - Should be "light" or "dark"

2. **Update theme colors:**
   - Edit `tailwind.config.js`
   - Ensure both light and dark themes are defined

3. **Clear localStorage:**
   ```javascript
   // In browser console:
   localStorage.clear()
   window.location.reload()
   ```

---

## General Debugging Tips

### Enable Debug Mode

**Backend:**
```python
# In webserver.py
uvicorn.run("webserver:app", log_level="debug")
```

**Frontend:**
```bash
# In webapp directory
VITE_DEBUG=true npm run dev
```

### Check Logs

**Backend logs:**
- Terminal output where `python webserver.py` is running
- `main-scanner-web.log` file

**Frontend logs:**
- Browser console (F12 → Console tab)
- Network requests (F12 → Network tab)

**Database logs:**
```bash
# Enable SQLite logging
sqlite3 historical_data.db
.log stdout
.stats on
SELECT * FROM scans;
```

### Collect Information for Support

If you need help, collect this information:

1. **System info:**
   ```bash
   python --version
   node --version
   npm --version
   ```

2. **Error messages:**
   - Full error text from terminal
   - Browser console errors (F12)
   - Screenshots if applicable

3. **Configuration:**
   - Operating system and version
   - Browser and version
   - Any modifications made

4. **Steps to reproduce:**
   - What were you doing when error occurred?
   - Can you reproduce it consistently?

### Test Each Component

**Test backend only:**
```bash
# Start backend
python webserver.py

# Test in browser
http://localhost:8080/docs

# Test API endpoints
curl http://localhost:8080/api/health
curl http://localhost:8080/api/scans/list
```

**Test frontend only:**
```bash
# Make sure backend is running first
cd webapp
npm run dev

# Open http://localhost:3000
# Check Network tab in DevTools
```

**Test database:**
```bash
# Check if database exists
ls -lh historical_data.db

# Check data
sqlite3 historical_data.db "SELECT COUNT(*) FROM scans;"
sqlite3 historical_data.db "SELECT * FROM scans ORDER BY scan_date DESC LIMIT 1;"
```

---

## Still Having Issues?

If none of these solutions work:

1. **Check full documentation:** `docs/WEBAPP.md`
2. **Review quickstart guide:** `QUICKSTART_WEBAPP.md`
3. **Check GitHub Issues:** https://github.com/Cyrexxis/RokTracker/issues
4. **Ask on Discord:** Contact Cyrexxis
5. **Create detailed bug report** with:
   - Error message (full text)
   - Steps to reproduce
   - System information
   - Logs (backend + browser console)
   - Screenshots

---

## Preventive Measures

To avoid issues:

✅ **Always run from root directory** (`d:\RokTracker\`)
✅ **Keep dependencies updated:** `pip install -r requirements_webapp.txt --upgrade`
✅ **Backup database regularly:** `copy historical_data.db historical_data.db.backup`
✅ **Use virtual environment** for Python dependencies
✅ **Clear cache periodically** (browser and React Query)
✅ **Monitor system resources** (CPU, RAM, disk space)
✅ **Test after updates** before relying on dashboard
✅ **Read error messages carefully** - they often contain the solution!

---

**Remember:** Most issues can be solved by:
1. Reading the error message
2. Checking logs
3. Restarting servers
4. Clearing cache
5. Reinstalling dependencies

Good luck! 🚀
