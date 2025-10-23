#!/bin/bash
# Start backend with .env loaded

cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Load .env variables from darwin root
set -a
source ../../.env
set +a

# Start uvicorn
nohup uvicorn app.main:app --host 0.0.0.0 --port 8091 > ~/darwin-production/logs/backend.log 2>&1 &

echo "Backend started with PID $!"