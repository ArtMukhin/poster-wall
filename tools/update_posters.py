#!/usr/bin/env python3
"""Poster Wall: prepare and publish new JPEG posters from ~/Desktop/PicsToPublish."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HOME = Path.home()
REPO = HOME / "Desktop" / "poster-wall"
INBOX = HOME / "Desktop" / "Additional"
SITE = REPO / "site"
PATTERN = re.compile(r"(const\s+files\s*=\s*)(\[[^;]*\])(\s*;)", re.S)

def run(*args):
    p = subprocess.run(args, cwd=str(REPO), text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT)
    if p.returncode:
        raise RuntimeError(f"{' '.join(map(str, args))}\n{p.stdout[-2500:]}")
    return p.stdout.strip()

def resize(source, destination, max_px, quality):
    subprocess.run(["/usr/bin/sips", "-s", "format", "jpeg",
                    "-s", "formatOptions", str(quality), "-Z", str(max_px),
                    str(source), "--out", str(destination)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

def main():
    if not (REPO / ".git").exists() or not (SITE / "index.html").exists():
        raise RuntimeError("Не найдена рабочая копия ~/Desktop/poster-wall.")
    if not INBOX.is_dir():
        INBOX.mkdir(parents=True)
        return "Создана папка PicsToPublish. Положите в нее постеры JPG и запустите еще раз."
    if run("git", "status", "--porcelain"):
        raise RuntimeError("В репозитории есть несохраненные изменения. Автопубликация остановлена.")
    run("git", "pull", "--ff-only", "origin", "main")
    index = SITE / "index.html"
    content = index.read_text(encoding="utf-8")
    match = PATTERN.search(content)
    if not match:
        raise RuntimeError("Не удалось найти список постеров в index.html.")
    names = json.loads(match.group(2))
    if not isinstance(names, list):
        raise RuntimeError("Некорректный список постеров.")
    originals = sorted(p for p in INBOX.iterdir() if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg"))
    added = []
    with tempfile.TemporaryDirectory(prefix="poster-wall-") as tmp:
        tmp = Path(tmp)
        for original in originals:
            digest = hashlib.sha256(original.read_bytes()).hexdigest()[:8]
            name = f"{original.stem}-{digest}.jpg"
            if name in names:
                continue
            if (SITE / "images" / name).exists() or (SITE / "thumbs" / name).exists():
                raise RuntimeError(f"Файл {name} существует, но отсутствует в списке галереи.")
            large, thumb = tmp / "large.jpg", tmp / "thumb.jpg"
            resize(original, large, 2000, 85)
            resize(large, thumb, 900, 80)
            (SITE / "images").mkdir(exist_ok=True)
            (SITE / "thumbs").mkdir(exist_ok=True)
            shutil.copy2(large, SITE / "images" / name)
            shutil.copy2(thumb, SITE / "thumbs" / name)
            names.append(name)
            added.append(name)
    if not added:
        return f"Новых постеров нет. В галерее {len(names)} работ."
    for name in names:
        if not (SITE / "images" / name).is_file() or not (SITE / "thumbs" / name).is_file():
            raise RuntimeError(f"Отсутствует изображение или миниатюра: {name}")
    updated = content[:match.start(2)] + json.dumps(names, ensure_ascii=False) + content[match.end(2):]
    index.write_text(updated, encoding="utf-8")
    run("git", "add", "site/index.html", "site/images", "site/thumbs")
    run("git", "commit", "-m", f"Add {len(added)} posters ({len(names)} total)")
    run("git", "push", "origin", "main")
    return (f"Отправлено на GitHub: {len(added)} новых постеров. "
            f"Всего: {len(names)}. GitHub Pages обновится после завершения сборки.")

if __name__ == "__main__":
    try:
        print(main())
    except Exception as exc:
        print(f"ОШИБКА: {exc}", file=sys.stderr)
        sys.exit(1)
