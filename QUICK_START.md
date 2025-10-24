# RokTracker Quick Start Guide

## 5-Minute Setup

### 1. Deploy to Railway (5 min)

```bash
# Commit and push
git add .
git commit -m "Deploy to Railway"
git push origin New_UI

# Go to https://railway.app
# Click "New Project" → "Deploy from GitHub"
# Select RokTracker repo
# Wait for deployment (3-5 minutes)
# Copy your public URL
```

### 2. Run Scanner Locally (30 seconds)

```bash
# On your machine, run:
python main.py

# Use the GUI to run scans
# Data saved automatically to historical_data.db
```

### 3. Sync Database to Railway (30 seconds)

```bash
# After scanning, upload data:
python sync_database.py --action upload --endpoint https://your-railway-url/upload-db

# Wait 1-2 minutes for cache to update
```

### 4. View Dashboard

```
Open: https://your-railway-url
See your scan data in the web dashboard!
```

---

## Files Created for You

| File | Purpose |
|------|---------|
| `requirements.txt` | Python dependencies for Railway |
| `Procfile` | Tells Railway how to run your app |
| `start.sh` | Builds React frontend on deployment |
| `.railwayignore` | Prevents unnecessary files from uploading |
| `sync_database.py` | Syncs database between local and Railway |
| `SETUP_LOCAL_SCANNER_RAILWAY_DASHBOARD.md` | Full setup guide |

---

## Environment Setup Checklist

- [ ] GitHub account (free)
- [ ] Railway account (free)
- [ ] Push code to GitHub
- [ ] Deploy to Railway
- [ ] Get Railway URL
- [ ] Run `python main.py` locally
- [ ] Run `python sync_database.py` to upload
- [ ] Open Railway URL in browser
- [ ] See your data!

---

## Common Commands

```bash
# Check database status
python sync_database.py --action info

# Upload to Railway
python sync_database.py --action upload --endpoint YOUR_URL/upload-db

# Download from Railway
python sync_database.py --action download --endpoint YOUR_URL/download-db

# Create backup
python sync_database.py --action backup

# Run scanner
python main.py
```

---

## Your Railway URL

Once deployed, find it at:
1. Go to https://railway.app
2. Click your project
3. Look for the "Public URL" section
4. It looks like: `https://roktracker-production.up.railway.app`

**Share this URL with your guild!**

---

## Free Tier Benefits

- ✅ $5/month free credit (enough for your app)
- ✅ 24/7 uptime
- ✅ Auto-deploys from GitHub
- ✅ Persistent database
- ✅ No credit card needed for basic tier

---

## Next: Deploy to Railway

See `SETUP_LOCAL_SCANNER_RAILWAY_DASHBOARD.md` for detailed instructions.
