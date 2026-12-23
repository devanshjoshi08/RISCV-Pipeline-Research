#!/bin/sh
# Preserve original captures; run one or more selected experiments with a fresh output tree.
set -eu
cd "$(dirname "$0")/.."
mkdir -p scratch/hinge
out=$(mktemp -d scratch/hinge/repeat.XXXXXX)
mkdir -p "$out/hinge"
cp hinge/*.cc hinge/*.sh hinge/*.py "$out/hinge"
echo "New measurements under $out"
cd "$out"
if [ "$#" -eq 0 ]; then set -- location timeline quiet graph pulse scope stable pacer mix third flip event;fi
for step;do
 case "$step" in
   test_phase|location|timeline|quiet|relaxed|pulse|scope|graph|pacer|mix|mix_layout|stable|third|flip|event) sh "hinge/$step.sh";;
   *) echo "Unsupported step $step" >&2;exit 2;;
 esac
done
