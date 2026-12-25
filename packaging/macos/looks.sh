#!/bin/bash
# looks.sh <core_test> <resources> <folder of the libraries> <out>: the core's made-up world with light and mist through MoltenVK, and
# the same without them through MoltenVK and Metal, then whether card and shader pick the same texels. Pictures, logs and times in <out>; no game and no BIOS.
set -euo pipefail
absolute() { python3 -c 'import os, sys; print(os.path.abspath(sys.argv[1]))' "$1"; }
program=$(absolute "$1") resources=$(absolute "$2") libraries=$(absolute "$3") out=$4
failed=0
for how in vulkan-1 vulkan-0 metal-0; do
    mkdir -p "$out/$how"
    if ! (
        cd "$out/$how"
        export DYLD_FALLBACK_LIBRARY_PATH=$libraries AVPE_TEST_RESOURCES=$resources AVPE_TEST_RENDERER=${how%-*} AVPE_TEST_LOOK=${how#*-}
        exec perl -e 'alarm 120; exec @ARGV' "$program" --gtest_filter='WorldLook.*'
    ) > "$out/$how/log" 2>&1; then
        failed=1
    fi
    echo "== $how"
    grep -a 'world look\|VK:\|MoltenVK version\|GPU requested\|mvk-error\|OK \]\|FAILED' "$out/$how/log" | head -60 || true
done
for how in vulkan metal; do
    mkdir -p "$out/texels-$how"
    (
        cd "$out/texels-$how"
        export DYLD_FALLBACK_LIBRARY_PATH=$libraries AVPE_TEST_RESOURCES=$resources AVPE_TEST_RENDERER=$how
        exec perl -e 'alarm 120; exec @ARGV' "$program" --gtest_filter='TexelEdges.*:GroundLayers.*'
    ) > "$out/texels-$how/log" 2>&1 || failed=1
    grep -a 'texel edges\|ground layers\|OK \]\|FAILED' "$out/texels-$how/log" || true
done
exit $failed
