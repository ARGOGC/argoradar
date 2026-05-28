#!/bin/bash
cd /Users/gc/Desktop/Cursor/argo-radar
source .venv/bin/activate
python run.py >> radar.log 2>&1
