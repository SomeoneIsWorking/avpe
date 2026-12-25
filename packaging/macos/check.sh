#!/bin/bash
# check.sh <package.zip> <results>: the package on a Mac without the game: the setup window, and the console ROM with an empty
# disc, which is this program's translated code at work. Pictures and logs go to the results.
set -euo pipefail
package=$1
mkdir -p "$2"
results=$(realpath "$2")

# A folder with a space and a Polish letter, as some players have; unpacked without the Mac's own tools, as some programs do.
work=$(mktemp -d)
place="$work/Łukasz AVPE"
unzip -q "$package" -d "$place"
app="$place/AVPE.app"
codesign --verify --deep --strict "$app"
codesign --display --entitlements - "$app"

# watch <name> <seconds> [argument...]: starts the program, takes a picture some seconds later and ends it.
watch() {
    local name=$1 seconds=$2
    shift 2
    "$app/Contents/MacOS/avpe" "$@" > "$results/$name-output.txt" 2>&1 &
    local program=$!
    sleep "$seconds"
    screencapture -x "$results/$name.png"
    if ! kill -0 $program 2> /dev/null; then
        tail -40 "$results/$name-output.txt"
        echo "$name: the program ended by itself" >&2
        return 1
    fi
    echo "$name: $(($(ps -o rss= -p $program) / 1024)) MB"
    sample $program 1 -mayDie > "$results/$name-sample.txt" 2>&1 || true
    kill -TERM $program
    for _ in {1..30}; do
        kill -0 $program 2> /dev/null || break
        sleep 1
    done
    if kill -0 $program 2> /dev/null; then
        kill -KILL $program
        echo "$name: it did not close" >&2
        return 1
    fi
    wait $program || { echo "$name: closed with $?" >&2; return 1; }
}

failed=0
watch setup 20 || failed=1
[ -d "$HOME/Library/Application Support/AVPE" ] || { echo "no data folder" >&2; failed=1; }

mkfile 4m "$work/empty.iso"
log="$results/console-rom.txt"
watch console-rom 30 -logfile "$log" "$work/empty.iso" || failed=1
grep -v 'Invalid binding' "$log" | tail -20
# It asks for the controllers once its picture is up. The picture itself is for eyes, and for the ConsoleRom test.
grep -q 'polled' "$results/console-rom-output.txt" || { echo "the console ROM did not come to its picture" >&2; failed=1; }
# Light and mist are for Vulkan only.
grep -q 'Vulkan Graphics Driver Info' "$log" || { echo "it does not draw through MoltenVK" >&2; failed=1; }
exit $failed
