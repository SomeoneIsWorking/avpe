#!/bin/bash
# window_test.sh <AVPE-macos-arm64.zip> <tests.zip> <disc> <saves> <results>: five minutes of the game in a window on the Mac of
# someone who said yes to it. Run it in that person's own session, with the screen on and unlocked. Silent; nobody has to touch anything.
#
#   app-1, app-2      the player's program, unchanged, opened as from the Finder, up to its films and title, twice; the second time
#                     with Metal's own counter, a part of macOS, in a corner of the picture, which writes down each frame
#   fight-1, fight-2  the test build in a window with the program's own look: a save is loaded and a battle played by steps, twice
#
# All starts together end within 300 seconds. It stops only what it started, by process number. It works in a folder inside the
# results and removes it at the end. If macOS refuses the program, that is the result: it stops and says so.
# Ends with 0: passed, 1: something failed or was too slow, 3: macOS refused, 75: this is not the moment, nothing was started.
set -uo pipefail
[ $# = 5 ] || { sed -n 2,3p "$0"; exit 2; }
for given in "$1" "$2" "$3" "$4"; do [ -e "$given" ] || { echo "not there: $given" >&2; exit 2; }; done
mkdir -p "$5" || exit 2
here=$(dirname "$(realpath "$0")")
package=$(realpath "$1") tests=$(realpath "$2") disc=$(realpath "$3") saves=$(realpath "$4") out=$(realpath "$5")
id=io.github.someoneisworking.avpe
most_seconds=300
report="$out/report.txt"
: > "$report"
say() { echo "$*" | tee -a "$report"; }
not_now() { say "not started: $*"; exit 75; }

# macOS asks its user before a program may read these.
for path in "$package" "$tests" "$disc" "$saves" "$out"; do
    case $path in
        "$HOME/Desktop/"* | "$HOME/Documents/"* | "$HOME/Downloads/"* | "$HOME/Library/"* | /Volumes/*)
            not_now "$path lies in a folder that macOS guards with a question; put it straight in the home folder" ;;
    esac
done
if [ -f "$here/SHA256SUMS" ]; then
    for file in "$package" "$tests"; do
        sum=$(shasum -a 256 "$file" | cut -d' ' -f1)
        grep -q "^$sum  $(basename "$file")\$" "$here/SHA256SUMS" || not_now "$file is not the one that was meant ($sum)"
    done
fi
xattr -p com.apple.quarantine "$package" > /dev/null 2>&1 &&
    not_now "the package carries the mark of a download, with which macOS refuses the program; the mark stays as it is"
pgrep -x avpe > /dev/null && not_now "AVPE runs already"
ioreg -n Root -d1 | grep -q '"CGSSessionScreenIsLocked"=Yes' && not_now "the screen is locked"

work=$(mktemp -d "$out/work-XXXXXX") || exit 2
app="$work/AVPE.app"
program=
awake=
helpers=()
# ends <pid> <seconds>: whether it is gone within that time.
ends() {
    local tenths=$(($2 * 10))
    while kill -0 "$1" 2> /dev/null; do
        [ $tenths -gt 0 ] || return 1
        sleep 0.1
        tenths=$((tenths - 1))
    done
}
stop_helpers() {
    [ ${#helpers[@]} = 0 ] || kill "${helpers[@]}" 2> /dev/null
    helpers=()
}

# Where macOS keeps things for this program, whatever its data folder is: <what kind>|<path>
caches=$(getconf DARWIN_USER_CACHE_DIR) || caches=/nowhere/
outside=(
    "data of a player|$HOME/Library/Application Support/AVPE"
    "preferences|$HOME/Library/Preferences/$id.plist"
    "window state|$HOME/Library/Saved Application State/$id.savedState"
    "cache|$HOME/Library/Caches/$id"
    "web storage|$HOME/Library/HTTPStorages/$id"
    "prepared graphics code|$caches$id"
)
look_outside() {
    local entry path
    for entry in "${outside[@]}"; do
        path=${entry#*|}
        if [ -e "$path" ]; then
            echo "${entry%%|*}: $(find "$path" -type f | wc -l | tr -d ' ') files, $(du -sk "$path" | cut -f1) KB, $path"
        else
            echo "${entry%%|*}: nothing"
        fi
    done
}
new_outside=()
for entry in "${outside[@]}"; do [ -e "${entry#*|}" ] || new_outside+=("${entry#*|}"); done

finish() {
    if [ -n "$program" ] && kill -0 "$program" 2> /dev/null; then
        kill -TERM "$program"
        ends "$program" 5 || kill -KILL "$program"
    fi
    stop_helpers
    [ -z "$awake" ] || kill "$awake" 2> /dev/null
    # What this test alone brought there. What was there before stays.
    local path
    for path in ${new_outside[@]+"${new_outside[@]}"}; do
        case $path in
            */"$id" | */"$id".plist | */"$id".savedState)
                [ ! -e "$path" ] || { rm -r "$path" && echo "removed again: $path" >> "$report"; } ;;
        esac
    done
    rm -rf "${work:?}"
}
trap finish EXIT
trap 'exit 130' INT TERM HUP

{
    sw_vers
    sysctl -n machdep.cpu.brand_string hw.memsize
    echo "session: $(launchctl managername)"
    system_profiler SPDisplaysDataType 2> /dev/null | grep -E 'Resolution|UI Looks|Main Display|Refresh'
    pmset -g batt | head -2
    pmset -g | grep -i lowpowermode
    uptime
} > "$out/machine.txt" 2>&1
{ unzip -q "$package" -d "$work" && unzip -q "$tests" -d "$work/tests"; } || { say "the packages do not open"; exit 1; }
codesign --verify --deep --strict "$app" || { say "the program's signature is broken"; exit 1; }
look_outside > "$out/outside-before.txt"
caffeinate -di -w $$ &
awake=$!

now() { perl -MTime::HiRes=time -e 'printf "%.2f\n", time'; }
since() { perl -e 'printf "%.1f", $ARGV[1] - $ARGV[0]' "$1" "$2"; }
# stamp <from> <to> <start>: copies the lines that come into a file, with the seconds since the start before each.
stamp() {
    perl -MTime::HiRes=time,sleep -e '
        my ($from, $to, $start) = @ARGV;
        open my $out, ">", $to or die;
        select $out; $| = 1;
        my $in;
        sleep 0.02 until open $in, "<", $from;
        while (1) {
            while (my $line = <$in>) { printf "%8.2f %s", time - $start, $line }
            sleep 0.02;
            seek $in, 0, 1;
        }' "$1" "$2" "$3" &
    helpers+=($!)
}
left() { echo $((most_seconds - SECONDS)); }

# watch_it <name> <most seconds>: until it ends or the time is over, with its memory and work each second. 0 where the time was over.
watch_it() {
    local over=$((SECONDS + $2)) weighed=
    while [ $SECONDS -lt $over ] && [ "$(left)" -gt 12 ]; do
        kill -0 "$program" 2> /dev/null || return 1
        {
            echo "$SECONDS s: $(ps -o rss=,%cpu= -p "$program" | awk '{printf "%d MB resident, %s %% of a processor", $1 / 1024, $2}')," \
                "heat $(notifyutil -g com.apple.system.thermalpressurelevel 2> /dev/null | awk '{print $2}')"
            if [ -z "$weighed" ] && [ $((over - SECONDS)) -le 5 ]; then
                weighed=1
                echo "$(footprint "$program" 2> /dev/null | grep -i -m1 'footprint:')"
            fi
        } >> "$out/$1/machine.txt"
        sleep 1
    done
}

prepared() { grep '^prepared' "$1" | sed -e 's/^[^:]*: //' -e 's|, /.*||'; }

# start_app <name> <seconds> [variable=value...]: the player's program, as the Finder starts it.
start_app() {
    local name=$1 folder="$out/$1" most=$2 start asked pid= opening variable with=()
    shift 2
    for variable; do with+=(--env "$variable"); done
    mkdir -p "$folder"
    look_outside > "$folder/outside-before.txt"
    start=$(now)
    : > "$work/$name.output"
    stamp "$work/$name.output" "$folder/output.txt" "$start"
    asked=$(now)
    # open does not come back while macOS asks its user something.
    open -n "$app" --stdout "$work/$name.output" --stderr "$work/$name.output" ${with[@]+"${with[@]}"} \
        --args -datapath "$work/data" -logfile "$folder/log.txt" -nofullscreen "$disc" 2> "$folder/open.txt" &
    opening=$!
    for _ in {1..100}; do
        pid=$(pgrep -f "$app/Contents/MacOS/avpe -datapath" | head -1)
        [ -z "$pid" ] || break
        sleep 0.1
    done
    program=$pid
    if [ -z "$pid" ] || ! ends "$opening" 10; then
        kill "$opening" 2> /dev/null
        {
            cat "$folder/open.txt"
            spctl --assess --type execute --verbose=4 "$app"
        } >> "$report" 2>&1
        say "$name: macOS did not start the program; it may show a question or a refusal. That is the result, and nothing was changed about it."
        exit 3
    fi
    say "$name: process $pid runs $(since "$asked" "$(now)") s after it was opened"
    if watch_it "$name" "$most"; then
        kill -TERM "$pid"
        ends "$pid" 10 || { kill -KILL "$pid"; say "$name: it did not close"; failed=1; }
    else
        say "$name: IT ENDED BY ITSELF"
        failed=1
    fi
    program=
    sleep 0.5
    stop_helpers
    look_outside > "$folder/outside-after.txt"
    judge_app "$name"
    say "$name: draws by $(grep -A3 -m1 'Graphics Driver Info' "$folder/log.txt" | tr '\n' ' ')"
    say "$name: prepared graphics code before: $(prepared "$folder/outside-before.txt"); after: $(prepared "$folder/outside-after.txt")"
}

# The program's own log for how long the graphics took to get ready; the counter's lines, "first frame, MB, MB, then for each frame
# the time since the one before and the graphics card's", for the rest.
judge_app() {
    awk -v name="$1" '
        FILENAME ~ /log.txt$/ && /\[ *[0-9.]+\]/{
            match($0, /\[ *[0-9.]+\]/)
            time = substr($0, RSTART + 1, RLENGTH - 2) + 0
            if (/Opening GS/) opening = time
            else if (opening && !ready && /Graphics Driver Info/) ready = time
        }
        FILENAME ~ /output.txt$/ && /metal-HUD: [0-9]/{
            count = split(substr($0, index($0, "metal-HUD: ") + 11), value, ",")
            took = 0
            for (i = 4; i < count; i += 2) {
                took += value[i]; frames++; card += value[i + 1]
                if (frames > 60 && value[i] > longest) longest = value[i]
                if (frames > 60 && value[i] > 50) late++
            }
            if (!seen++) first = $1 - took / 1000
            all += took
        }
        END {
            if (ready) printf "%s: graphics ready %.1f s after it began with them, %.1f s after the start\n", name, ready - opening, ready
            if (all) printf "%s: first frame shown about %.1f s after the start; %d frames in %.1f s; after the first 60 the longest was %.0f ms and %d took more than 50; graphics card %.2f ms a frame\n", \
                name, first, frames, all / 1000, longest, late, card / frames
        }' "$out/$1/log.txt" "$out/$1/output.txt" | tee -a "$report"
}

# start_fight <name> <most seconds>: a save is loaded and the battle played by the steps, pictures by the program itself.
start_fight() {
    local name=$1 folder="$out/$1" start contents="$work/tests/AVPE.app/Contents" result
    mkdir -p "$folder" "$work/$name/console"
    cp -R "$saves" "$work/$name/console/saves"
    look_outside > "$folder/outside-before.txt"
    start=$(now)
    : > "$work/$name/log"
    stamp "$work/$name/log" "$folder/log.txt" "$start"
    env AVPE_TEST_DISC="$disc" AVPE_TEST_RESOURCES="$contents/Resources" AVPE_TEST_STEPS="$here/job/fight.steps" \
        AVPE_TEST_WINDOW=1 AVPE_TEST_CLOCK=device AVPE_TEST_SPEED=1 AVPE_TEST_LOOK=1 \
        perl -e 'chdir shift or die; exec @ARGV or die' "$work/$name" "$contents/MacOS/core_test" --gtest_filter='GameRun.*' > "$work/$name/log" 2>&1 &
    program=$!
    if watch_it "$name" "$2"; then
        kill -TERM "$program"
        ends "$program" 5 || kill -KILL "$program"
        say "$name: not done in its time"
        failed=1
    fi
    wait "$program"
    result=$?
    program=
    sleep 0.5
    stop_helpers
    cp "$work/$name"/*.png "$folder/" 2> /dev/null
    look_outside > "$folder/outside-after.txt"
    say "$name: ended with $result"
    [ $result = 0 ] || failed=1
    judge "$name"
    say "$name: prepared graphics code before: $(prepared "$folder/outside-before.txt"); after: $(prepared "$folder/outside-after.txt")"
}

# The battle is played from frame 1500 to 3900, after the save and the mission are loaded.
judge() {
    awk -v name="$1" '
        function number(pattern, skip) { return match($0, pattern) ? substr($0, RSTART + skip, RLENGTH - skip) + 0 : 0 }
        / a window of /{ sub(/^ *[0-9.]+ /, ""); print name ": " $0 }
        / frame 60: /{ first = $1 }
        / frame [0-9]+: [0-9.]+ s, longest /{
            frame = $3 + 0
            stop = number("longest [0-9.]+", 8)
            if (frame > 1500) {
                seconds = $4 - last
                if (seconds > slowest) { slowest = seconds; at = frame }
                played += seconds
                frames += 60
                if (stop > longest) longest = stop
                late += number("late [0-9]+", 5)
                cost = number("graphics card [0-9.]+", 14)
                card += cost
                if (cost > dearest) dearest = cost
            } else {
                if (frame == 1500) mission = $1
                if (stop > before) before = stop
            }
            memory = number("at most [0-9]+ MB", 8)
            last = $4 + 0
        }
        /left out/{ out = out "\n  " $0 }
        /the window is covered/{ covered++ }
        END {
            if (!frames || !played) { print name ": no battle was played"; exit 1 }
            rate = frames / played
            printf "%s: a second of pictures shown %.1f s after the start, in the battle after %.1f s\n", name, first, mission
            printf "%s: %.1f s of battle at %.1f frames a second, the slowest second %.1f (up to frame %d)\n", name, played, rate, 60 / slowest, at
            printf "%s: longest frame %.1f ms, late frames %d of %d; longest stop before the battle %.0f ms\n", name, longest, late, frames, before
            printf "%s: graphics card %.2f ms a frame, at most %.2f; memory at most %d MB\n", name, card * 60 / frames, dearest, memory
            if (out) print name ": LIGHT OR MIST WAS LEFT OUT" out
            if (covered) print name ": the window was covered " covered " times, so its times do not count"
            good = rate >= 59 && 60 / slowest >= 50 && !out && !covered
            print name ": " (good ? "pass" : "NO PASS")
            exit !good
        }' "$out/$1/log.txt" > "$out/$1/judged.txt" || failed=1
    tee -a "$report" < "$out/$1/judged.txt"
}

failed=0
# Its settings, made by the program itself, then silent.
"$app/Contents/MacOS/avpe" -datapath "$work/data" --test-config > "$out/settings.txt" 2>&1 &
program=$!
ends "$program" 15 || { say "macOS does not let the program run, or it hangs. That is the result."; exit 3; }
wait "$program" || { say "the program did not make its settings"; exit 3; }
program=
ini="$work/data/PCSX2/inis/PCSX2.ini"
perl -0pi -e 's/(\[SPU2\/Output\][^\[]*?\nBackend = )[^\n]*/$1Null/; s/(\[SPU2\/Output\][^\[]*?\nOutputMuted = )[^\n]*/$1true/' "$ini"
{ grep -q '^Backend = Null' "$ini" && grep -q '^OutputMuted = true' "$ini"; } || { say "the program could not be made silent"; exit 1; }

SECONDS=0
start_app app-1 40
start_app app-2 30 MTL_HUD_ENABLED=1 MTL_HUD_LOG_ENABLED=1 MTL_HUD_LOG_SHADER_ENABLED=1
start_fight fight-1 105
start_fight fight-2 105
say "all starts together: $SECONDS s"
look_outside > "$out/outside-after.txt"
while IFS= read -r file; do
    mv "$file" "$out/"
    say "a crash was written down: $(basename "$file")$(grep -q libMTLHud "$out/$(basename "$file")" && echo ", with Metal's own counter at work, which is not a part of the program")"
    failed=1
done < <(find "$HOME/Library/Logs/DiagnosticReports" -maxdepth 1 -newer "$out/machine.txt" \( -name 'avpe*' -o -name 'core_test*' \) 2> /dev/null)
[ $failed = 0 ] && say "RESULT: PASS" || say "RESULT: NO PASS"
exit $failed
