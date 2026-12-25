#!/bin/bash
# job.sh <marine|fight|save|finished|renderers|layers|wakes> <sha256 of tests.zip> <inputs> <games> <out>: the game on a Mac, for the queue of the machine's own
# session. No window, no sound, everything in a folder of its own that is deleted at the end. Only pictures, the log and the
# numbers go to <out>, never a save, a state or memory. It ends at once, with 75, when the Mac gets hot or its user needs it.
#
#   marine  Marine 1 to the first orders: by the PS2's clock, for its checksums to be held against x86's, then as the program
#   fight   the big fight by the PS2's clock, for its checksums too, then at the game's speed as the program plays it, then by Metal
#   wakes   how late the Mac wakes a program, by how it sleeps
#   layers  one draw by MoltenVK and by Metal: whether a pixel of the ground's upper layers is missing, without the game
#   save    a save and a load in Marine 1
#   finished  pictures from the first frames through a load into the fight, with a player's own settings, by MoltenVK and by Metal
#   renderers  the fight by Metal, through MoltenVK, and there with light and soft mist, and what each costs the graphics card
#
# The queue closes the folder where macOS keeps made shaders, and through MoltenVK each new kind of draw then takes 0.27 s, the start
# 18 s; a player's Mac does not do that (compiles.sh). Longest and late frames there say nothing about the game.
#
# Every picture is the one a window would get, with all that is drawn over the game (AVPE/FinishedPicture.h).
#
# <inputs> holds tests.zip of tools/package_macos.py --tests and, for the fights, the folder `saves`; <games> the disc.
set -euo pipefail
job=$1 sum=$2 inputs=$3 games=$4 out=$5
steps=$(realpath "$(dirname "$0")")/job

echo "$sum  $inputs/tests.zip" | shasum -a 256 -c -
work=$(mktemp -d "${TMPDIR:-/tmp}/avpe.XXXXXX")
program= stopped=
finish() {
    [ -z "$program" ] || kill -KILL "$program" 2> /dev/null || true
    rm -rf "${work:?}"
}
trap finish EXIT
unzip -q "$inputs/tests.zip" -d "$work"
app="$work/AVPE.app/Contents"
AVPE_TEST_DISC=$(find "$games" -name '*.chd' | head -1)
export AVPE_TEST_DISC AVPE_TEST_RESOURCES="$app/Resources" TMPDIR=$work TZ=UTC

# Why the Mac is not to be bothered now, or nothing. The queue pauses a job on a hot Mac, and its time stands still then: a gap
# between two looks. The load counts this run's own three threads too.
cores=$(getconf _NPROCESSORS_ONLN)
last_look=$(date +%s)
too_much() { # <most load>
    local heat load now
    now=$(date +%s)
    if [ $((now - last_look)) -gt 15 ]; then
        echo "the run was paused"
        return
    fi
    # 0 nominal, 1 moderate, 2 heavy, and worse
    heat=$(notifyutil -g com.apple.system.thermalpressurelevel 2> /dev/null | awk '{print $2}') || heat=
    if [ "${heat:-0}" -ge 2 ]; then
        echo "the Mac is hot (level $heat)"
        return
    fi
    load=$(sysctl -n vm.loadavg 2> /dev/null | awk '{print $2}') || load=
    awk -v busy="${load:-0}" -v most="$1" 'BEGIN { if (busy + 0 > most) print "the Mac is busy (load " busy ")" }'
}

# Bringing the job's files is work too, and the load tells of the last minute: until there is room for this run's threads.
wait_for_room() {
    local waited=0 reason
    while last_look=$(date +%s); reason=$(too_much $((cores - 3))); [ -n "$reason" ]; do
        if [ "$waited" -ge 600 ]; then
            echo "not started, $reason" | tee "$out/stopped.txt" >&2
            exit 75
        fi
        sleep 10
        waited=$((waited + 10))
    done
    echo "$waited s until there was room"
}

# play <name> <steps> <most seconds> [variable=value...]
play() {
    local name=$1 file=$2 most=$3
    shift 3
    wait_for_room
    local folder="$work/$name"
    mkdir -p "$folder/console" "$out/$name"
    if [ "$job" = fight ] || [ "$job" = probe ] || [ "$name" = "fight-${name#fight-}" ] || [ "$job" = finished ] || [ "$job" = renderers ]; then
        cp -R "$inputs/saves" "$folder/console/saves"
        # The game shows their dates, so they lie in its memory.
        find "$folder/console/saves" -exec touch -t 202612241200 {} +
    fi
    (cd "$folder" && exec env "$@" AVPE_TEST_STEPS="$steps/$file.steps" "$app/MacOS/core_test" --gtest_filter='GameRun.*') > "$folder/log" 2>&1 &
    program=$!
    local waited=0
    last_look=$(date +%s)
    while kill -0 "$program" 2> /dev/null; do
        if [ $((waited % 5)) = 0 ]; then
            local reason
            reason=$(too_much "$cores")
            last_look=$(date +%s)
            echo "$waited s:$(uptime | sed 's/.*averages*://'), heat $(notifyutil -g com.apple.system.thermalpressurelevel 2> /dev/null | awk '{print $2}')" \
                >> "$out/$name/machine.txt"
            if [ -n "$reason" ]; then
                kill -KILL "$program"
                stopped="$name: stopped after $waited s, $reason"
            fi
        fi
        if [ "$waited" -ge "$most" ]; then
            sample "$program" 2 -mayDie > "$out/$name/hangs.txt" 2>&1 || true
            kill -KILL "$program"
            stopped="$name: not done after $most s"
        fi
        sleep 1
        waited=$((waited + 1))
    done
    local result=0
    wait "$program" || result=$?
    program=
    cp "$folder"/*.png "$folder"/probe.* "$out/$name/" 2> /dev/null || true
    grep -v 'ds2 slot0\|NotConnected\|GSScreenshot' "$folder/log" > "$out/$name/log.txt" || true
    grep '^frame [0-9]*: [0-9]' "$folder/log" > "$out/$name/frames.txt" || true
    echo "$name: ended with $result after $waited s"
    if [ -n "$stopped" ]; then
        echo "$stopped" | tee "$out/stopped.txt" >&2
        exit 75
    fi
    return $result
}

program_as_played=(AVPE_TEST_CLOCK=device AVPE_TEST_SCALE=3 AVPE_TEST_LOOK=1)
failed=0
case $job in
    marine)
        play exact exact 120 || failed=1
        play marine marine 120 "${program_as_played[@]}" AVPE_TEST_SPEED=1 || failed=1
        ;;
    fight)
        play exact-fight exact-fight 120 || failed=1
        play fight fight 120 "${program_as_played[@]}" AVPE_TEST_SPEED=1 || failed=1
        play fight-metal fight 120 "${program_as_played[@]}" AVPE_TEST_SPEED=1 AVPE_TEST_LOOK= AVPE_TEST_RENDERER=metal || failed=1
        ;;
    cost)
        for turn in 1 2; do
            for any in 0 1; do
                for what in marine fight; do
                    play "$what-$turn-$any" $what 120 "${program_as_played[@]}" AVPE_PROBE_ANY=$any AVPE_PROBE_ROUND=0 || failed=1
                done
            done
        done
        ;;
    probe)
        play old probe-fight 100 "${program_as_played[@]}" AVPE_TEST_SPEED=1 AVPE_PROBE_ANY=0 AVPE_PROBE_ROUND=0 || failed=1
        play any probe-fight 100 "${program_as_played[@]}" AVPE_TEST_SPEED=1 AVPE_PROBE_ANY=1 AVPE_PROBE_ROUND=0 || failed=1
        play both probe-fight 100 "${program_as_played[@]}" AVPE_TEST_SPEED=1 AVPE_PROBE_ANY=1 AVPE_PROBE_ROUND=1 || failed=1
        play any-metal probe-fight 100 "${program_as_played[@]}" AVPE_TEST_SPEED=1 AVPE_TEST_LOOK= AVPE_TEST_RENDERER=metal AVPE_PROBE_ANY=1 AVPE_PROBE_ROUND=0 || failed=1
        ;;
    finished)
        play finished finished 120 "${program_as_played[@]}" AVPE_TEST_SPEED=1 AVPE_TEST_PLAYER=1 || failed=1
        play finished-metal finished 120 "${program_as_played[@]}" AVPE_TEST_SPEED=1 AVPE_TEST_PLAYER=1 AVPE_TEST_LOOK= AVPE_TEST_RENDERER=metal || failed=1
        ;;
    # The same fight as fast as it goes, by Metal, by MoltenVK, and by MoltenVK with light and soft mist, in turns, so that a warm Mac
    # tells on all.
    renderers)
        for turn in 1 2; do
            play "metal-$turn" fight 120 "${program_as_played[@]}" AVPE_TEST_LOOK= AVPE_TEST_RENDERER=metal || failed=1
            play "vulkan-$turn" fight 120 "${program_as_played[@]}" AVPE_TEST_LOOK= AVPE_TEST_RENDERER=vulkan || failed=1
            play "look-$turn" fight 120 "${program_as_played[@]}" AVPE_TEST_RENDERER=vulkan || failed=1
        done
        ;;
    layers)
        for renderer in vulkan metal; do
            wait_for_room
            mkdir -p "$work/$renderer" "$out/$renderer"
            (cd "$work/$renderer" && AVPE_TEST_RENDERER=$renderer exec perl -e 'alarm 100; exec @ARGV' "$app/MacOS/core_test" --gtest_filter='GroundLayers.*') \
                > "$out/$renderer/log.txt" 2>&1 || failed=1
            cp "$work/$renderer"/ground-layers.png "$out/$renderer/" || true
            grep 'ground layers' "$out/$renderer/log.txt" || true
        done
        ;;
    # How late this Mac wakes a program without a window.
    wakes) "$(dirname "$0")/wakes.sh" here ;;
    save) play save save 120 "${program_as_played[@]}" AVPE_TEST_SPEED=1 || failed=1 ;;
    *) echo "no such job: $job" >&2; exit 2 ;;
esac
exit $failed
