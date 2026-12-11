#!/bin/sh
# Block until the editor answers remote Python. A project's first open compiles shaders: 10-40 min.
cd "$(dirname "$0")"
for i in $(seq 1 ${1:-160}); do python uepy.py -c "print(1)" >/dev/null 2>&1 && { echo "editor up"; exit 0; }; sleep 15; done
echo timeout; exit 1
