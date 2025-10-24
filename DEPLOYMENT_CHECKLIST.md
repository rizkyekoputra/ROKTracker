# RokTracker Deployment Checklist

## Status: ✅ Ready to Deploy

All files have been created and committed to GitHub.

---

## Deployment Workflow

### Phase 1: Deploy to Railway ✅ READY

**Timeline**: 5-10 minutes

```bash
Step 1: Go to https://railway.app
        Sign up (free) with GitHub

Step 2: Create new project
        Click "Deploy from GitHub"
        Select RokTracker repository

Step 3: Wait for deployment
        Railway will auto-detect Python
        Build will take 3-5 minutes

Step 4: Get public URL
        Navigate to "Deployments"
        Find "Public URL"
        Example: https://roktracker-production.up.railway.app

Step 5: Test dashboard
        Open the URL in browser
        Should see empty dashboard (no data yet)
```

### Phase 2: Run Local Scanner ✅ READY

**Timeline**: Ongoing (run whenever you want)

```bash
Step 1: Open terminal in d:\RokTracker

Step 2: Run scanner
        python main.py

Step 3: Use GUI to perform scans
        Select scanner type (Kingdom, Alliance, etc)
        Configure settings
        Run scan
        Data saved to historical_data.db
```

### Phase 3: Sync Database ✅ READY

**Timeline**: 1-2 minutes per sync

```bash
Step 1: After scanning, open terminal

Step 2: Upload database to Railway
        python sync_database.py --action upload --endpoint https://YOUR_RAILWAY_URL/upload-db

        Replace YOUR_RAILWAY_URL with your actual Railway URL
        Example: https://roktracker-production.up.railway.app

Step 3: Wait 1-2 minutes for cache

Step 4: Refresh dashboard in browser
        Data should appear!

Step 5: Share URL with guild
        https://YOUR_RAILWAY_URL
```

---

## What's Already Done

### Files Created
- ✅ `requirements.txt` - Python dependencies
- ✅ `Procfile` - Railway entry point
- ✅ `start.sh` - Build script for React frontend
- ✅ `.railwayignore` - Deployment exclusions
- ✅ `sync_database.py` - Database sync utility
- ✅ Updated `webserver.py` - Port configuration for Railway

### Documentation Created
- ✅ `QUICK_START.md` - 5-minute setup
- ✅ `SETUP_LOCAL_SCANNER_RAILWAY_DASHBOARD.md` - Detailed guide
- ✅ `RAILWAY_DEPLOYMENT.md` - Technical details
- ✅ `DEPLOYMENT_CHECKLIST.md` - This file

### Code Changes
- ✅ Modified `webserver.py` to use Railway's PORT env variable
- ✅ All changes committed to GitHub (New_UI branch)

---

## Step-by-Step Deployment

### 1. Deploy Web Dashboard (First Time Only)

Go to: https://railway.app

```
New Project
    ↓
Deploy from GitHub
    ↓
Authorize Railway
    ↓
Select: RokTracker repository
    ↓
Click Deploy
    ↓
Wait 3-5 minutes
    ↓
Get Public URL
```

**Save your Railway URL** - you'll need it!

---

### 2. Run Scanner (Anytime)

```bash
cd d:\RokTracker
python main.py
```

Use the GUI to:
- Configure scanner settings
- Select scan type (Kingdom, Alliance, Honor, Seed)
- Run scans
- Monitor progress

Data is automatically saved to `historical_data.db`

---

### 3. Sync to Web Dashboard

```bash
# After completing scans, sync database:
python sync_database.py --action upload --endpoint https://YOUR_RAILWAY_URL/upload-db

# Wait 1-2 minutes
# Refresh your dashboard URL
# See data appear!
```

---

## Database Sync Reference

### Before First Sync
```bash
# Check if database was created
python sync_database.py --action info
```

### Upload to Railway
```bash
python sync_database.py --action upload --endpoint https://your-railway-url/upload-db
```

### Download from Railway
```bash
python sync_database.py --action download --endpoint https://your-railway-url/upload-db
```

### Backup Before Syncing
```bash
python sync_database.py --action backup
```

---

## Free Tier Economics

| Service | Cost | Notes |
|---------|------|-------|
| Railway | Free ($5/mo credit) | Easily covers small apps |
| GitHub | Free | Public/private repos |
| Local Scanner | Free | Runs on your machine |
| **Total** | **$0/month** | Completely free! |

---

## Troubleshooting

### Dashboard shows "Frontend not found"
- Wait for Railway build to complete
- Check Logs in Railway dashboard
- Might need to push code again

### Database upload fails
- Check internet connection
- Verify Railway URL is correct
- Make sure `sync_database.py` is in project root

### No data in dashboard
- Run scanner first: `python main.py`
- Complete at least one scan
- Sync database: `python sync_database.py --action upload --endpoint YOUR_URL/upload-db`
- Wait 1-2 minutes for cache

### Railway deployment failed
- Check Railway Logs tab
- Common issues:
  - `start.sh` not executable - should auto-fix
  - Node not found - check `webapp/package.json` exists
  - Port already in use - Railway handles this automatically

---

## Important Notes

### Database Storage
- **Local**: `d:\RokTracker\historical_data.db` (on your machine)
- **Railway**: Mirror copy (for web dashboard)
- **Backup**: `historical_data_backup.db` (auto-created by sync script)

### URL Sharing
- Your Railway URL is your public web dashboard
- You can share it with your guild
- Anyone with the URL can view scan data
- Data only updates when you sync (every time you run scanner)

### Scheduling Syncs (Optional)
For automated syncing every 30 minutes:
1. Windows Task Scheduler
2. Create task that runs every 30 min
3. Action: `python sync_database.py --action upload --endpoint YOUR_URL/upload-db`

---

## Next Steps

1. **Go to Railway**: https://railway.app
2. **Deploy**: Follow Phase 1 above
3. **Get URL**: Save your public URL
4. **Run Scanner**: `python main.py`
5. **Sync Data**: `python sync_database.py --action upload --endpoint YOUR_URL/upload-db`
6. **View Dashboard**: Open your Railway URL
7. **Share**: Give URL to your guild!

---

## Questions?

- **Railway Docs**: https://docs.railway.app
- **This Repository**: Check GitHub README
- **Database Sync Help**: See `SETUP_LOCAL_SCANNER_RAILWAY_DASHBOARD.md`

---

## Summary

✅ **All setup files are ready**
✅ **Code is committed to GitHub**
✅ **Just need to deploy to Railway**
✅ **Then run scanner locally**
✅ **Sync database whenever you scan**

**You're ready to go! 🚀**
