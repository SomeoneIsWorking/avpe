#!/bin/bash
# busy.sh <tests.zip> <results>: the console ROM in its window for half a minute, alone and then while other programs want every processor:
# how many frames are late, and the priority of each thread (31 is ordinary work, 46 and more what the user looks at). All of it is
# started by the logged-in user's launchd: what a hosted runner starts itself is held below ordinary work, whatever it asks for.
set -euo pipefail
mkdir -p "$2"
results=$(realpath "$2")
if [ -z "${AVPE_BUSY_HERE:-}" ]; then
    label=local.avpe.busy
    plist="$results/$label.plist"
    /usr/bin/python3 - "$plist" "$label" "$(realpath "$0")" "$(realpath "$1")" "$results" <<'PY'
import plistlib, sys
plist, label, script, package, results = sys.argv[1:]
with open(plist, "wb") as file:
    plistlib.dump({"Label": label, "ProgramArguments": ["/bin/bash", script, package, results], "RunAtLoad": True, "ProcessType": "Interactive",
                   "EnvironmentVariables": {"AVPE_BUSY_HERE": "1"}, "StandardOutPath": f"{results}/report.txt",
                   "StandardErrorPath": f"{results}/report.txt"}, file)
PY
    launchctl bootstrap "gui/$(id -u)" "$plist"
    for _ in $(seq 280); do
        grep -q '^over$' "$results/report.txt" 2> /dev/null && break
        sleep 1
    done
    launchctl bootout "gui/$(id -u)/$label" 2> /dev/null || true
    cat "$results/report.txt"
    exit
fi
work=$(realpath "$(mktemp -d "$HOME/avpe-XXXXXX")")
unzip -q "$1" -d "$work"
mkfile 4m "$work/empty.iso"
echo "1800 end" > "$work/steps"
contents="$work/AVPE.app/Contents"
load=()
trap '[ ${#load[@]} = 0 ] || kill "${load[@]}"; rm -r "$work"' EXIT
for name in first quiet busy; do
    if [ $name = busy ]; then
        for _ in $(seq $((2 * $(sysctl -n hw.ncpu)))); do
            yes > /dev/null &
            load+=($!)
        done
    fi
    mkdir "$work/$name"
    (cd "$work/$name" && exec env AVPE_TEST_RESOURCES="$contents/Resources" AVPE_TEST_DISC="$work/empty.iso" AVPE_TEST_STEPS="$work/steps" \
        AVPE_TEST_WINDOW=1 AVPE_TEST_CLOCK=device AVPE_TEST_SPEED=1 "$contents/MacOS/core_test" --gtest_filter='GameRun.*' > "$results/$name.txt" 2>&1) &
    game=$!
    sleep 15
    ps -M -p $game > "$results/$name-threads.txt" || true
    wait $game || echo "$name: ended with $?"
    echo "$name: $(grep -ac 'late: ' "$results/$name.txt" || true) late frames"
    cat "$results/$name-threads.txt"
    grep -a '^frame [0-9]*: ' "$results/$name.txt" | sed -n '10,30p' | cut -c1-160
done
echo over
