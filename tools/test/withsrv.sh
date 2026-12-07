#!/bin/bash
# run a command with the local test server up for just its duration
cd /home/claude/mob/srv && python3 -m http.server 8766 >/dev/null 2>&1 & S=$!
sleep 1; cd /home/claude/mob; "$@"; R=$?; kill $S 2>/dev/null; exit $R
