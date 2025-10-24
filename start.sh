#!/bin/bash
set -e

echo "=== RokTracker Deployment Starting ==="

# Install Node dependencies and build React frontend
echo "Building React frontend..."
cd webapp
npm install --production
npm run build
cd ..

echo "Frontend build complete!"

# Start the web server
echo "Starting web server..."
python webserver.py
