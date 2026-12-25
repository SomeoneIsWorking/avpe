#!/bin/bash
# first_start.sh <package.zip> <results>: what this macOS says to a player who opens the package from the web for the first time: the mark
# that a browser leaves is set, then the app is opened as from the Finder. Gatekeeper's word and pictures go to the results.
set -euo pipefail
mkdir -p "$2"
results=$(realpath "$2")
place="$HOME/Downloads/avpe-first-start"
mkdir -p "$place"
unzip -q "$1" -d "$place"
app="$place/AVPE.app"
{
    sw_vers
    spctl --status || true
    xattr -r -w com.apple.quarantine "0083;$(printf %x "$(date +%s)");Safari;$(uuidgen)" "$app"
    spctl --assess --type execute --verbose=4 "$app" || true
    # It does not come back before the question is answered.
    open "$app" &
    opening=$!
    sleep 20
    screencapture -x "$results/asks.png"
    pgrep -fl 'AVPE.app/Contents/MacOS/avpe' || echo "the program does not run"
    kill $opening 2> /dev/null || true
} > "$results/first-start.txt" 2>&1
cat "$results/first-start.txt"
