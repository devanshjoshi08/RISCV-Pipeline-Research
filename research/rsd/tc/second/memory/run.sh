#!/bin/bash
set -eu -o pipefail
cd "$(dirname "$0")"
step=$1
w=$2
old=$3
extra=$4
extended=$5
eight=$6
new=$7
transfer=$8
grid=ct30,ct38,cl30,cl38
run() {
    local name=$1 cohort=$2 imgs=$3
    shift 3
    python3 -B execute.py "$w/core" "$w/$name" "$old" "$extra" "$imgs" \
        --cohort "$cohort" --grid "$grid" --jobs 4 "$@" | tee "$w/$name.log"
}
case $step in
    smoke)
        for policy in native rotate confirm; do
            export CONFIRM=0
            sweep=0
            if test "$policy" = rotate; then sweep=1; fi
            if test "$policy" = confirm; then export CONFIRM=1; fi
            run "${policy}_depthconv" all "$extended" --single depthconv --sweep "$sweep"
            run "${policy}_gsm_dec" extra "$transfer" --single gsm_dec --sweep "$sweep"
        done
        ;;
    full)
        export CONFIRM=1
        # Reuse the eight already measured confirmation jobs, checking their images again.
        mkdir "$w/dev" "$w/transfer"
        cp -R "$w"/confirm_depthconv/depthconv_* "$w/dev/"
        cp -R "$w"/confirm_gsm_dec/gsm_dec_* "$w/transfer/"
        run dev all "$extended" --resume
        run eight extra "$eight"
        run new extra "$new"
        run transfer extra "$transfer" --resume
        ;;
    *) exit 2;;
esac
