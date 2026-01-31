#!/bin/bash
export PYTHONPATH=/home/sandbox/.local/lib/python3.10/site-packages:$PYTHONPATH
cd /data/virtualorg_shared/ws_pre/e86d762a-6c44-494f-9837-08ecabbe2870/backend
exec python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8001
