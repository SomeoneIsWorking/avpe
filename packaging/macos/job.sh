#!/bin/bash
# job.sh <marine|fight|save> <sha256 of tests.zip> <inputs> <games> <out>: the game on a Mac, for the queue of the machine's own
# session. No window, no sound, everything in a folder of its own that is deleted at the end. Only pictures, the log and the
# numbers go to <out>, never a save, a state or memory.
#
#   marine  Marine 1 to the first orders: by the PS2's clock, for its checksums to be held against x86's, then as the program
#   fight   the big fight by the PS2's clock, for its checksums too, then at the game's speed, then as fast as the Mac can
#   save    a save and a load in Marine 1
#
# <inputs> holds tests.zip of tools/package_macos.py --tests and, for the fight, the folder `saves`; <games> the disc.
set -euo pipefail
job=$1 sum=$2 inputs=$3 games=$4 out=$5
steps=$(realpath "$(dirname "$0")")/job

echo "$sum  $inputs/tests.zip" | shasum -a 256 -c -
work=$(mktemp -d "${TMPDIR:-/tmp}/avpe.XXXXXX")
program=
finish() {
    [ -z "$program" ] || kill -KILL "$program" 2> /dev/null || true
    rm -rf "${work:?}"
}
trap finish EXIT
unzip -q "$inputs/tests.zip" -d "$work"
app="$work/AVPE.app/Contents"
AVPE_TEST_DISC=$(find "$games" -name '*.chd' | head -1)
export AVPE_TEST_DISC AVPE_TEST_RESOURCES="$app/Resources" TMPDIR=$work TZ=UTC

# play <name> <steps> <most seconds> [variable=value...]
play() {
    local name=$1 file=$2 most=$3
    shift 3
    local folder="$work/$name"
    mkdir -p "$folder/console" "$out/$name"
    if [ -d "$inputs/saves" ]; then
        cp -R "$inputs/saves" "$folder/console/saves"
        # The game shows their dates, so they lie in its memory.
        find "$folder/console/saves" -exec touch -t 202612241200 {} +
    fi
    (cd "$folder" && exec env "$@" AVPE_TEST_STEPS="$steps/$file.steps" "$app/MacOS/core_test" --gtest_filter='GameRun.*') > "$folder/log" 2>&1 &
    program=$!
    local waited=0
    while kill -0 "$program" 2> /dev/null; do
        # What else the Mac does, and whether it slows down for the heat.
        if [ $((waited % 10)) = 0 ]; then
            { echo "$waited s:$(uptime | sed 's/.*averages*://')"; pmset -g therm 2>&1 | grep -i 'limit\|level' || true; } >> "$out/$name/machine.txt"
        fi
        if [ "$waited" -ge "$most" ]; then
            sample "$program" 2 -mayDie > "$out/$name/hangs.txt" 2>&1 || true
            kill -KILL "$program"
            echo "$name: not done after $most s" >&2
        fi
        sleep 1
        waited=$((waited + 1))
    done
    local result=0
    wait "$program" || result=$?
    program=
    cp "$folder"/*.png "$out/$name/" 2> /dev/null || true
    grep -v 'ds2 slot0\|NotConnected\|GSScreenshot' "$folder/log" > "$out/$name/log.txt" || true
    grep '^frame [0-9]*: [0-9]' "$folder/log" > "$out/$name/frames.txt" || true
    echo "$name: ended with $result after $waited s"
    return $result
}

program_as_played=(AVPE_TEST_CLOCK=device AVPE_TEST_SCALE=3)
failed=0
case $job in
    marine)
        play exact exact 120 || failed=1
        play marine marine 120 "${program_as_played[@]}" AVPE_TEST_SPEED=1 || failed=1
        ;;
    fight)
        play exact-fight exact-fight 120 || failed=1
        play fight fight 120 "${program_as_played[@]}" AVPE_TEST_SPEED=1 || failed=1
        play fight-fast fight 120 "${program_as_played[@]}" || failed=1
        ;;
    save) play save save 120 "${program_as_played[@]}" AVPE_TEST_SPEED=1 || failed=1 ;;
    *) echo "no such job: $job" >&2; exit 2 ;;
esac
exit $failed
