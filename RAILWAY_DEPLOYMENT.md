# RokTracker Deployment Guide for Railway.app

## What We've Done

Created the necessary files for Railway to deploy your app:

1. **requirements.txt** - Python dependencies (webserver only, no UI packages)
2. **start.sh** - Build script that installs Node dependencies and builds React frontend
3. **Procfile** - Tells Railway what command to run
4. **.railwayignore** - Prevents unnecessary files from being deployed

## Prerequisites

1. **GitHub Account** (free) - https://github.com/signup
2. **Railway Account** (free) - https://railway.app

## Deployment Steps

### Step 1: Prepare Your Repository

```bash
# Make sure all changes are committed
git add .
git commit -m "Add Railway deployment configuration"
git push origin main
```

### Step 2: Deploy on Railway

1. Go to https://railway.app
2. Click **"Start New Project"**
3. Select **"Deploy from GitHub"**
4. Authorize Railway to access your GitHub
5. Select your **RokTracker** repository
6. Click **"Deploy Now"**

Railway will automatically:
- Detect Python app
- Install dependencies from `requirements.txt`
- Run `start.sh` to build your React frontend
- Start the webserver

### Step 3: Access Your App

After deployment completes:
1. Go to **"Deployments"** tab in Railway
2. Click your deployment to see the logs
3. Find your public URL (looks like `https://roktracker-production.up.railway.app`)
4. Share this URL with your guild!

## Free Tier Details

- **Free Monthly Credit**: $5/month (renewed every month)
- **Typical Cost**: ~$2-3/month for your app
- **Database**: SQLite database persists between restarts
- **24/7 Uptime**: Yes, your app runs continuously

## Important Notes

### Database Storage
- Your `historical_data.db` is stored in the Railway container
- It persists between deployments as long as you don't delete the service
- **WARNING**: If you delete the service, your database is lost
- **Backup**: Download your database regularly:
  ```bash
  # In Railway dashboard, use "Shell" to download the database
  ```

### Running Your Scanners

Currently, the deployment only includes the web server. To run your scanners on Railway:

**Option A: Manual Scans** (Easiest)
- Use the Railway Shell to manually run scanners
- Limited but works for testing

**Option B: Scheduled Jobs** (Recommended)
- Upgrade to Railway's paid plan with Cron Jobs
- Run scanner every 30 minutes automatically

**Option C: External Scanner**
- Keep running your scanner locally on your machine
- It writes to the same database when accessed via Railway

## Environment Variables

You can set environment variables in Railway dashboard if needed:
- Click **Variables** in your service
- Add any Python environment variables there

## Monitoring

In Railway Dashboard:
- **Logs** - See what your app is doing
- **Metrics** - CPU/Memory usage
- **Shell** - SSH into the container to debug

## Troubleshooting

### App won't build
- Check the **Logs** tab
- Make sure `start.sh` is executable
- Verify `requirements.txt` has all needed packages

### Database is empty
- Your database starts empty
- You need to run your scanner to populate it
- Use Railway Shell or run scanner locally

### Port issues
- Railway automatically assigns the PORT environment variable
- We already configured `webserver.py` to use `os.getenv("PORT")`
- No manual configuration needed

## Next Steps

1. Commit and push to GitHub
2. Deploy via Railway
3. Test at your public URL
4. Set up scanner to populate database
5. Share URL with your guild!

## Questions?

Check Railway docs: https://docs.railway.app
