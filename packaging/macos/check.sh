#!/bin/bash
# check.sh <package.zip> <results>: the package on a Mac without the game: the setup window, and the console ROM with an empty
# disc, which is this program's translated code at work, through MoltenVK and by Metal where MoltenVK is missing. Pictures and logs go
# to the results.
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
settings="$HOME/Library/Application Support/AVPE/PCSX2/inis/PCSX2.ini"
# console_rom <name> <Vulkan|Metal>: it runs with this for the graphics, finds no game, and the program says so in its setup window.
console_rom() {
    local log="$results/$1.txt"
    watch "$1" 30 -logfile "$log" "--unjudged-game=$work/empty.iso" || failed=1
    grep -v 'Invalid binding' "$log" | tail -20
    # Both of the console's processors had a part in this line. The ROM's own picture is for the ConsoleRom test; no player gets it.
    grep -qF 'found no game to start: [openbios:osd] drive' "$log" || { echo "$1: the console ROM did not run up to its look at the disc" >&2; failed=1; }
    grep "Graphics Driver Info" "$log" | tail -1 | grep -q "$2" || { echo "$1: it does not draw by $2" >&2; failed=1; }
}
# Light and mist are for Vulkan only.
console_rom console-rom Vulkan

# Where MoltenVK does not start: chosen by the core, and after a start that was set to Vulkan and failed.
rm "$app/Contents/Frameworks/libMoltenVK.dylib"
codesign --force --sign - --preserve-metadata=entitlements,flags "$app"
console_rom without-moltenvk Metal
grep -q '^\[EmuCore/GS\]' "$settings" || printf '\n[EmuCore/GS]\n' >> "$settings"
sed -i '' -e '/^Renderer = /d' -e 's|^\[EmuCore/GS\]$|&\
Renderer = 14|' "$settings"
console_rom vulkan-fails Metal
exit $failed
