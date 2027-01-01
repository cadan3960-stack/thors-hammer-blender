#!/bin/bash
# Builds the browser version into bin/site. AOT=1 compiles the game to native WebAssembly (slower build, much faster game).
set -e; cd "$(dirname "$0")"; python3 sizes.py; mkdir -p bin; python3 pack.py & P=$!
AOT=${AOT:-0} dotnet publish -c Release --nologo -v q -o bin/pub </dev/null 2>&1 | grep -E " error |rror\(s\)" | sort -u | tee bin/errors.txt || true
wait $P; if grep -q ' error ' bin/errors.txt; then echo 'BUILD FAILED'; exit 1; fi; mkdir -p bin/site; rm -rf bin/site/_framework; cp -r bin/pub/wwwroot/_framework bin/site/; find bin/site/_framework \( -name '*.br' -o -name '*.gz' -o -name '*.map' \) -delete; cp site/* bin/site/; du -sh bin/site; find bin/site -type f | wc -l
rm -rf bin/site/engine; mv bin/site/_framework bin/site/engine # some hosts reserve names that begin with _
