#!/bin/bash
# One-time installer. Run from the local poster-wall checkout.
set -euo pipefail
REPO="$HOME/Desktop/poster-wall"
APP="$HOME/Desktop/POSTER WALL UPDATER.app"
if [ ! -f "$REPO/tools/update_posters.py" ]; then
  echo "Не найден $REPO/tools/update_posters.py"
  exit 1
fi
TMP="$(mktemp -t poster-wall-launcher)"
trap 'rm -f "$TMP"' EXIT
cat > "$TMP" <<'APPLESCRIPT'
on run
    set scriptPath to (POSIX path of (path to home folder)) & "Desktop/poster-wall/tools/update_posters.py"
    try
        set resultText to do shell script "/usr/bin/python3 " & quoted form of scriptPath & " 2>&1"
        display dialog resultText buttons {"OK"} default button "OK" with title "POSTER WALL UPDATER"
    on error errorText
        display dialog errorText buttons {"OK"} default button "OK" with title "POSTER WALL UPDATER — ошибка" with icon stop
    end try
end run
APPLESCRIPT
/usr/bin/osacompile -o "$APP" "$TMP"
echo "Приложение установлено: $APP"
echo "Положите JPG в ~/Desktop/PicsToPublish и дважды нажмите POSTER WALL UPDATER.app"
