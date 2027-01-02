#!/bin/bash
# Builds the headless host and runs every check at once. Usage: run_checks.sh [full-playthrough seeds...]
cd "$(dirname "$0")/Headless" && dotnet build -c Release --nologo -v q </dev/null 2>&1 | grep -E " error |rror\(s\)" | sort -u; O=${OUT:-/tmp/dmd-checks}; mkdir -p "$O"
run() { n=$1; shift; timeout "${LIMIT:-170}" dotnet bin/Release/net10.0/Headless.dll "$@" >"$O/$n.txt" 2>&1 </dev/null; echo "$n: exit $?  $(tail -1 "$O/$n.txt")"; }
if [ -z "$ONLY_PLAY" ]; then run levels check levels & run talk check talk & run screens check screens & run frontier check frontier & wait; fi
for s in ${SEEDS:-1}; do run "play$s" play "$s" $ARGS & done; wait
