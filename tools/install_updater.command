#!/bin/bash
# One-time installer. Keeps the repository hidden and places only the app on Desktop.
set -euo pipefail
REPO="$HOME/.poster-wall"
APP="$HOME/Desktop/POSTER WALL UPDATER.app"
if [ ! -d "$HOME/Desktop/PicsToPublish" ]; then
  echo "Не найдена папка ~/Desktop/PicsToPublish"
  exit 1
fi
if [ -e "$REPO" ] && [ ! -d "$REPO/.git" ]; then
  echo "Путь $REPO занят другой папкой. Ничего не изменено."
  exit 1
fi
if [ -d "$REPO/.git" ]; then
  git -C "$REPO" pull --ff-only origin main
else
  git clone ssh://git@ssh.github.com:443/ArtMukhin/poster-wall.git "$REPO"
fi
TMP="$(mktemp -t poster-wall-launcher)"
trap 'rm -f "$TMP"' EXIT
cat > "$TMP" <<'APPLESCRIPT'
on run
    set scriptPath to (POSIX path of (path to home folder)) & ".poster-wall/tools/update_posters.py"
    try
        set resultText to do shell script "/usr/bin/python3 " & quoted form of scriptPath & " 2>&1"
        display dialog resultText buttons {"OK"} default button "OK" with title "POSTER WALL UPDATER"
    on error errorText
        display dialog errorText buttons {"OK"} default button "OK" with title "POSTER WALL UPDATER — ошибка" with icon stop
    end try
end run
APPLESCRIPT
/usr/bin/osacompile -o "$APP" "$TMP"
echo "Готово: $APP"
