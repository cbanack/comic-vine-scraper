#!/bin/bash
#
# This script allows you to do basic development tasks on the
# ComicVineScraper from within Linux, as long as you have Wine
# installed.  It allows the scraper dialog to be run, unit tests
# to be run, and the distributable .crplugin file to be created.
#
# It does NOT allow you to fully test the script in ComicRackCE;
# to do that, you will need to use ComicRackCE running in Windows
# or get it running in Wine on Linux.
#
# Author: 🦎 Cory Banack, December 2026 🔥
#

set -euo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
REPO_DIR=$(realpath -e -- "$SCRIPT_DIR/../..")

# where our simulated windows 'instance' lives.
export WINEPREFIX="$REPO_DIR/tools/wine/wineprefix"

# don't write cach or config files to our home folder
export XDG_CACHE_HOME="$REPO_DIR/tools/wine/xdg/cache"
export XDG_CONFIG_HOME="$REPO_DIR/tools/wine/xdg/config"

# don't add wine .desktop associations in ~/.local/shared/applications
export WINEDLLOVERRIDES="winemenubuilder.exe=d"

# locations of key directories for the build process
export SRC_DIR="$REPO_DIR/src"
export BUILD_DIR="$REPO_DIR/build"

# iron python executable.  if not present, install it here
# only change this if you installed it elsewhere.
IPY="$REPO_DIR/tools/wine/IronPython/net45/ipy.exe"

# preferred DPI setting.  without it, scraper windows end up
# looking way too small on high resolution monitors.
WIN_DPI=300


# 1. now load helper functions from our winescripts
source "$REPO_DIR/tools/wine/scripts/initwine.sh"
source "$REPO_DIR/tools/wine/scripts/targets.sh"

# 2. check args from user
usage() {
    printf '\nUsage: %s {run|tests|dist|clean}\n\n' "${0##*/}" >&2
    exit 2
}
[[ $# -eq 1 ]] || usage

# 3. check that user has wine installed if needed
if [[ "$1" == run || "$1" == tests ]] && ! command -v wine >/dev/null 2>&1; then
    printf '\nError: this requires wine, which doesn''t seem to be installed.\n\n' "$1" >&2
    exit 127
fi

# 4. run the user's chosen target
case "$1" in
    run)   run ;;
    tests) test ;;
    dist)  dist ;;
    clean) clean ;;
    *)     usage ;;
esac
