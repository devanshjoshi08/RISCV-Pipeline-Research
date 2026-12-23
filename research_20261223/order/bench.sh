#!/bin/sh
set -eu
exec sh "$(dirname "$0")/fixed.sh" run
