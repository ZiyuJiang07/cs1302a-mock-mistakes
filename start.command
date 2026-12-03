#!/bin/bash
cd "$(dirname "$0")"
PORT=13020
(sleep 0.5 && open "http://127.0.0.1:${PORT}") &
PORT=${PORT} python3 -B app.py
