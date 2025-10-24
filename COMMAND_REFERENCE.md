# RokTracker Command Reference

Quick command reference for common operations.

## Scanner Commands

### Run Scanner (Main GUI)
```bash
python main.py
```
Opens the PyWebView GUI where you can run all scanner types (Kingdom, Alliance, Honor, Seed).

---

## Database Sync Commands

### Check Database Status
```bash
python sync_database.py --action info
```
Shows:
- Database file location and size
- List of tables
- Row counts for each table
- Latest scan information

Example output:
```json
{
  "status": "ok",
  "file_path": "historical_data.db",
  "file_size_mb": 2.5,
  "last_modified": "2024-10-24T15:30:00",
  "tables": ["scans", "governor_data", ...],
  "row_counts": {
    "scans": 5,
    "governor_data": 1250
  },
  "latest_scan": {
    "scan_id": "scan_123",
    "scan_date": "2024-10-24",
    "scan_name": "Kingdom Scan"
  }
}
```

### Create Database Backup
```bash
python sync_database.py --action backup
```
Creates `historical_data_backup.db` before syncing. Safe to do anytime.

### Compress Database
```bash
python sync_database.py --action compress
```
Creates `historical_data.db.gz` for manual inspection or backup.

### Upload Database to Railway
```bash
python sync_database.py --action upload --endpoint https://your-railway-url/upload-db
```
Syncs local database to Railway. Do this after scanning.

**Replace** `your-railway-url` with your actual Railway URL.

Example:
```bash
python sync_database.py --action upload --endpoint https://roktracker-production.up.railway.app/upload-db
```

### Download Database from Railway
```bash
python sync_database.py --action download --endpoint https://your-railway-url/download-db
```
Syncs Railway database back to your local machine.

---

## Git Commands

### Check Status
```bash
git status
```
Shows all changes, staged files, and untracked files.

### Stage All Changes
```bash
git add .
```

### Commit Changes
```bash
git commit -m "Your commit message"
```

### Push to GitHub
```bash
git push origin New_UI
```

---

## Complete Workflow Example

### Day 1: First Time Setup

```bash
# 1. Deploy to Railway (manual via https://railway.app)
# 2. Copy your Railway URL

# 3. Run scanner locally
python main.py

# 4. Perform scans in GUI (let it complete)

# 5. Sync database to Railway
python sync_database.py --action upload --endpoint https://your-railway-url/upload-db

# 6. Check dashboard
# Open https://your-railway-url in browser
# Wait 1-2 minutes for cache to update
```

### Day 2-N: Regular Scanning

```bash
# 1. Run scanner
python main.py

# 2. Perform scans

# 3. Sync results
python sync_database.py --action upload --endpoint https://your-railway-url/upload-db

# 4. Check dashboard
# Your data updates automatically
```

### Emergency: Restore from Backup

```bash
# 1. Check if backup exists
ls -la historical_data_backup.db

# 2. Restore from backup
cp historical_data_backup.db historical_data.db

# 3. Verify
python sync_database.py --action info
```

---

## Environment Variables (Advanced)

### Set Custom Database Path
```bash
# Windows
set ROKTRACKER_DB=custom_path.db
python main.py

# Linux/Mac
export ROKTRACKER_DB=custom_path.db
python main.py
```

### Railway Port Configuration
Railway automatically sets the `PORT` environment variable. `webserver.py` reads this automatically.

---

## Troubleshooting Commands

### Verify Python Installation
```bash
python --version
```
Should show Python 3.8+

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Check Database File
```bash
python sync_database.py --action info
```

### Monitor Railway Logs
```
Go to: https://railway.app
→ Click your project
→ Click "Logs" tab
→ Monitor real-time logs
```

---

## File Locations

| File | Purpose |
|------|---------|
| `main.py` | Scanner application (run to scan) |
| `webserver.py` | Web server (runs on Railway) |
| `historical_data.db` | Local database (auto-created) |
| `historical_data_backup.db` | Automatic backup |
| `sync_database.py` | Database sync utility |
| `.railwayignore` | Railway deployment config |
| `requirements.txt` | Python dependencies |

---

## Common Issues & Fixes

### Issue: "Database not found"
```bash
python main.py
# This creates the database
```

### Issue: "Sync failed"
```bash
# Check database exists
python sync_database.py --action info

# Check internet connection
# Verify Railway URL is correct
```

### Issue: "Railway shows error"
```bash
# Check Railway logs at https://railway.app
# Look for error messages
# Common fixes:
#   - Wait for build to complete
#   - Push code again: git push origin New_UI
#   - Check Procfile and start.sh exist
```

### Issue: "Dashboard empty"
```bash
# Make sure you've run scanner
python main.py

# Check database has data
python sync_database.py --action info

# Sync again
python sync_database.py --action upload --endpoint YOUR_URL/upload-db

# Wait 1-2 minutes
# Refresh dashboard
```

---

## Quick Start Alias (Optional)

Create shortcuts for common commands in your terminal profile:

```bash
# Add to ~/.bashrc or set as Windows aliases

# Start scanner
alias scan="python main.py"

# Check database
alias db-info="python sync_database.py --action info"

# Upload to Railway
alias sync-up="python sync_database.py --action upload --endpoint YOUR_URL/upload-db"

# Download from Railway
alias sync-down="python sync_database.py --action download --endpoint YOUR_URL/upload-db"
```

---

## Help & Documentation

- **QUICK_START.md** - 5-minute setup
- **SETUP_LOCAL_SCANNER_RAILWAY_DASHBOARD.md** - Full guide
- **DEPLOYMENT_CHECKLIST.md** - Phase-by-phase walkthrough
- **SETUP_SUMMARY.txt** - Visual overview
- **Railway Docs** - https://docs.railway.app

---

## Your Railway URL

Once deployed, your URL looks like:
```
https://roktracker-production.up.railway.app
```

Find it at: https://railway.app → Your Project → Public URL

**Save it!** Use it in all sync commands and share with your guild.
