#!/bin/bash
# compiles.sh <tests.zip>: how long a Mac takes to make shaders through MoltenVK and by Metal, twice each: as a player starts the program,
# and with the folder closed where macOS keeps what Metal's compiler made, as the queue of the maintainer's Mac closes it to its jobs.
set -euo pipefail
work=$(realpath "$(mktemp -d "$HOME/avpe.XXXXXX")")
unzip -q "$1" -d "$work"
app="$work/AVPE.app/Contents"
closed='(version 1)(allow default)(deny file-read* file-write* (subpath "/private/var/folders"))'
mkdir "$work/tmp"
for how in free closed; do
    for renderer in vulkan metal; do
        for turn in 1 2; do
            within=()
            [ "$how" = free ] || within=(sandbox-exec -p "$closed")
            mkdir "$work/$how-$renderer-$turn"
            (cd "$work/$how-$renderer-$turn" && env TMPDIR="$work/tmp" AVPE_TEST_RESOURCES="$app/Resources" AVPE_TEST_RENDERER=$renderer \
                AVPE_TEST_LOOK=0 ${within[@]+"${within[@]}"} "$app/MacOS/core_test" --gtest_filter='WorldLook.*') > "$work/log" 2>&1 || echo "failed"
            echo "$how, $renderer, run $turn: $(grep -a 'world look [01]:' "$work/log" | tail -1); $(grep -a 'OK \]\|FAILED' "$work/log" | head -1)"
        done
    done
done
