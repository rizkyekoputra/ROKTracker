#!/bin/bash
# Install Node dependencies and build React frontend
cd webapp
npm install
npm run build
cd ..

# Start the web server
python webserver.py
