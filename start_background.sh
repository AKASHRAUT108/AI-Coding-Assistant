#!/bin/bash
cd ~/AI-Coding-Assistant
source venv/Scripts/activate
nohup python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > server.log 2>&1 &
echo "Server started in background! PID: $!"
echo "Check logs with: tail -f server.log"
echo "Stop server with: kill $!"
