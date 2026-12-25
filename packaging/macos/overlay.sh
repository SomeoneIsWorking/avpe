#!/bin/bash
# overlay.sh <package.zip> <results>: pictures of the console ROM on a hosted Mac, whose corner says "Loading", by several ways that
# MoltenVK can be told to work, and by Metal. Three pictures each, to see whether the word is whole.
set -uo pipefail
mkdir -p "$2"
results=$(realpath "$2")
work=$(realpath "$(mktemp -d "$HOME/avpe-XXXXXX")")
unzip -q "$1" -d "$work"
mkfile 4m "$work/empty.iso"
try() {
    local name=$1
    shift
    env "$@" "$work/AVPE.app/Contents/MacOS/avpe" -datapath "$work/data" -logfile "$results/$name.log" "$work/empty.iso" > "$results/$name.txt" 2>&1 &
    local program=$!
    for turn in 1 2 3; do
        sleep "$([ $turn = 1 ] && echo 20 || echo 2)"
        screencapture -x "$results/$name-$turn.png"
    done
    kill -TERM $program
    wait $program
}
try plain-first A=1
try plain-second A=1
try no-argument-buffers MVK_CONFIG_USE_METAL_ARGUMENT_BUFFERS=0
try no-private-api MVK_CONFIG_USE_METAL_PRIVATE_API=0
try one-by-one MVK_CONFIG_SYNCHRONOUS_QUEUE_SUBMITS=1 MVK_CONFIG_PREFILL_METAL_COMMAND_BUFFERS=0
try prefilled MVK_CONFIG_PREFILL_METAL_COMMAND_BUFFERS=1
try fences MVK_CONFIG_VK_SEMAPHORE_SUPPORT_STYLE=0
try no-heaps MVK_CONFIG_USE_MTLHEAP=0
