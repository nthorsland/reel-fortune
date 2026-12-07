#!/bin/bash
# Rebuilds the working layout the scripts expect. Paths inside the scripts are fixed to /home/claude.
# Usage (from a fresh clone):  bash tools/restore.sh
set -e
R=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p /home/claude/mob/srv/f /home/claude/mob/srv/assets /home/claude/mob/shots /home/claude/blend
cp "$R"/tools/build/*.py "$R"/tools/build/*.js /home/claude/mob/
cp "$R"/tools/build/base-v11.html /home/claude/Reel-Fortune-v11.html
cp "$R"/tools/test/*.js "$R"/tools/test/*.py "$R"/tools/test/*.sh /home/claude/mob/ && chmod +x /home/claude/mob/withsrv.sh
cp "$R"/tools/test/fonts/* /home/claude/mob/srv/f/
cp "$R"/tools/blender/*.py /home/claude/blend/
cp "$R"/assets/* /home/claude/mob/srv/assets/
# three.js r128 and its GLTFLoader for local testing
if [ ! -f /home/claude/mob/srv/GLTFLoader.js ]; then
  T=$(mktemp -d); (cd "$T" && npm pack three@0.128.0 >/dev/null && tar xzf three-0.128.0.tgz package/build/three.min.js package/examples/js/loaders/GLTFLoader.js)
  cp "$T"/package/build/three.min.js "$T"/package/examples/js/loaders/GLTFLoader.js /home/claude/mob/srv/
fi
# Blender as a Python module (bpy 5.x needs Python 3.13) for headless modelling, baking and GLB export
if [ ! -x /home/claude/bvenv/bin/python ]; then
  python3.13 -m venv /home/claude/bvenv && /home/claude/bvenv/bin/pip install -q bpy pillow numpy
fi
echo "Restored. Build the preview: cd /home/claude/mob && python3 v13patch.py && python3 mkt13.py"
