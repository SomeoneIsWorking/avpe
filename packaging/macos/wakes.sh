#!/bin/bash
# wakes.sh [here]: how late this Mac wakes a program, by how it was started: `wakes.mm`. `here` stays without a window and starts nothing
# outside this program, for a Mac that somebody uses.
set -euo pipefail
work=$(mktemp -d "${TMPDIR:-/tmp}/avpe.XXXXXX")
clang++ -std=c++20 -fobjc-arc -framework Cocoa "$(dirname "$0")/wakes.mm" -o "$work/wakes"
"$work/wakes" none "started here"
[ "${1:-}" = here ] && exit 0
nice -n 10 "$work/wakes" none "started with nice"
taskpolicy -b "$work/wakes" none "in the background"

# As the queue of the maintainer's Mac starts its jobs: from an agent of the user's session.
for kind in none Interactive; do
    label=local.avpe.wakes.$kind
    /usr/bin/python3 - "$work" "$label" "$kind" <<'PY'
import plistlib, sys
work, label, kind = sys.argv[1:]
agent = {"Label": label, "ProgramArguments": [f"{work}/wakes", "none", f"started by launchd, type {kind}"], "RunAtLoad": True,
         "StandardOutPath": f"{work}/{kind}.txt", "StandardErrorPath": f"{work}/{kind}.txt"}
if kind != "none":
    agent["ProcessType"] = kind
with open(f"{work}/{kind}.plist", "wb") as file:
    plistlib.dump(agent, file)
PY
    launchctl bootstrap "gui/$(id -u)" "$work/$kind.plist" || { echo "launchd refused it"; continue; }
    for _ in {1..90}; do
        grep -q 'activity' "$work/$kind.txt" 2> /dev/null && break
        sleep 1
    done
    cat "$work/$kind.txt"
    launchctl bootout "gui/$(id -u)/$label" || true
done

# A player's: an app with its window.
app="$work/Wakes.app/Contents"
mkdir -p "$app/MacOS"
cp "$work/wakes" "$app/MacOS/wakes"
cat > "$app/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict><key>CFBundleExecutable</key><string>wakes</string><key>CFBundleIdentifier</key><string>local.avpe.wakes</string>
<key>CFBundlePackageType</key><string>APPL</string></dict></plist>
PLIST
codesign -s - "$work/Wakes.app"
for how in window hidden; do
    open -W --stdout "$work/$how.txt" "$work/Wakes.app" --args "$how" "an app, $how" || true
    cat "$work/$how.txt"
done
