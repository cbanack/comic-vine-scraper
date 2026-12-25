#
# Prepare a dedicated Wine 'prefix' that lets us run the script
# targets in a simulated windows environment.
#
# Author: 🦎 Cory Banack, December 2026 🔥
#


# initialize wine at our custom $WINEPREFIX location
initialize_wine() {
    export WINEDEBUG=fixme-all WINEPREFIX

    if [[ ! -f "$IPY" ]]; then
        printf '\nIronPython executable not found:\n\n   %s\n' "$IPY" >&2
        printf '\nGet the .zip for IronPython 2.7 and unzip ' >&2
        printf 'it into the expected location.\n\n' >&2
        return 1
    fi
    if [[ ! -f "$WINEPREFIX/system.reg" || ! -f "$WINEPREFIX/user.reg" ]]; then
        local boot_log status=0
        boot_log=$(mktemp "${TMPDIR:-/tmp}/cvs-wineboot.XXXXXX") || return
        wine wineboot.exe -u >"$boot_log" 2>&1 || status=$?

        # Check the live registry rather than waiting for .reg files on disk.
        if (( status == 0 )); then
           wine reg query 'HKCU\Control Panel\Desktop' >>"$boot_log" 2>&1 || status=$?
        fi

        if (( status != 0 )); then
           printf 'Wine prefix setup or registry check failed: %s (exit: %s)\n' \
              "$WINEPREFIX" "$status" >&2
           cat -- "$boot_log" >&2
           printf 'Initialization log saved at %s\n' "$boot_log" >&2
           return "$status"
        fi

        rm -f -- "$boot_log"

    fi
    set_wine_dpi "$WIN_DPI"
}


# set a custom DPI for Wine, or else everything will look very, very tiny
set_wine_dpi() {
    local dpi="$1" key='HKCU\Control Panel\Desktop'
    local wanted current

    printf -v wanted '0x%x' "$dpi" || return
    current=$(
        wine reg query "$key" /v LogPixels 2>/dev/null |
            awk '$1 == "LogPixels" { sub(/\r$/, "", $NF); print tolower($NF) }'
    ) || current=

    if [[ "$current" != "$wanted" ]]; then
        wine reg add "$key" /v LogPixels /t REG_DWORD /d "$dpi" /f >/dev/null || return
        # Restart the prefix session so the next process sees the new DPI.
        wine wineboot.exe --shutdown || return
        wineserver -w
    fi
}