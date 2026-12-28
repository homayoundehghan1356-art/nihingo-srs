#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
انتشار محتوای تازهٔ «مرور ژاپنی» در مخزن گیت‌هاب (به‌روزرسانی شبانهٔ درس‌ها و لغت‌ها)
=====================================================================================

این اسکریپت آخرین فایل‌های محتوایی را از پوشهٔ مینی‌اپ Pickle
(`mini-apps/nihongo-srs/`) برمی‌دارد و در `docs/content/` می‌گذارد تا GitHub Pages
آن‌ها را سرو کند؛ سپس `manifest.json` را با نسخهٔ جدید و زمان به‌روزرسانی می‌نویسد و
در پایان همان محتوا را داخل دارایی‌های اپ اندروید
(`nihongo-apk/app/src/main/assets/www/`) هم کپی می‌کند تا اپ تازه‌نصب‌شده هم
آخرین محتوا را همراه خودش داشته باشد.

فایل‌هایی که همگام می‌شوند:
    words.js, audio-map.js, audio.mp3, nosrat-lessons.js,
    nosrat-*.mp3, Vazirmatn-*.ttf
و فایل رابط کاربری (index.html) دست نمی‌خورد، چون نسخهٔ بازطراحی‌شدهٔ اپ در
`docs/content/index.html` زندگی می‌کند. اگر خواستی عمداً همان index قدیمی مینی‌اپ
جایگزین شود، سوئیچ `--with-index-from-source` را بده.

نمونهٔ اجرا:
    python3 scripts/publish_content.py                # انتشار عادی (فقط اگر تغییری باشد نسخه بالا می‌رود)
    python3 scripts/publish_content.py --bump         # اجبار به بالا بردن نسخه
    python3 scripts/publish_content.py --dry-run      # فقط بررسی و گزارش، بدون نوشتن
    python3 scripts/publish_content.py --source /path/to/nihongo-srs
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent            # ریشهٔ مخزن (android-apk-project)
DOCS_CONTENT = ROOT / "docs" / "content"
APK_ASSETS = ROOT / "nihongo-apk" / "app" / "src" / "main" / "assets" / "www"

CORE_FILES = ["words.js", "audio-map.js", "audio.mp3", "nosrat-lessons.js"]
FONT_PATTERN = "Vazirmatn-*.ttf"
LESSON_PATTERN = "nosrat-*.mp3"
TEHRAN = timezone(timedelta(hours=3, minutes=30))


def sha256_short(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:12]


def count_words(text: str) -> int:
    return len(re.findall(r'\{\s*"id"\s*:\s*"[^"]+"', text))


def count_audio_clips(text: str) -> int:
    return len(re.findall(r'^\s*"(w[0-9a-z]+)"\s*:\s*\[', text, re.M))


def parse_lessons(text: str):
    """لیست درس‌های نصرت را از nosrat-lessons.js می‌خواند (بدون نیاز به Node)."""
    out = []
    for m in re.finditer(r'\{\s*"n"\s*:\s*(\d+)\s*,\s*"title"\s*:\s*"((?:[^"\\]|\\.)*)"', text):
        n = int(m.group(1))
        title = m.group(2)
        window = text[m.end(): m.end() + 60000]
        fm = re.search(r'"file"\s*:\s*"([^"]+)"', window)
        dm = re.search(r'"durationSec"\s*:\s*([0-9.]+)', window)
        out.append({
            "n": n,
            "title": title,
            "file": fm.group(1) if fm else "nosrat-%02d.mp3" % n,
            "durationSec": float(dm.group(1)) if dm else 0.0,
        })
    # حذف تکراری‌ها (اگر الگو دوبار خورده باشد) بر اساس شمارهٔ درس
    seen, uniq = set(), []
    for item in out:
        if item["n"] in seen:
            continue
        seen.add(item["n"])
        uniq.append(item)
    return uniq


def find_source(explicit: str | None) -> Path:
    if explicit:
        p = Path(explicit).expanduser().resolve()
        if not p.is_dir():
            sys.exit("پوشهٔ منبع پیدا نشد: %s" % p)
        return p
    candidates = [
        ROOT.parent / "mini-apps" / "nihongo-srs",
        ROOT / "mini-apps" / "nihongo-srs",
        ROOT.parent.parent / "mini-apps" / "nihongo-srs",
    ]
    for c in candidates:
        if c.is_dir() and (c / "words.js").exists():
            return c
    sys.exit(
        "پوشهٔ mini-apps/nihongo-srs پیدا نشد. با --source مسیر آن را بده."
    )


def human_kb(n: int) -> str:
    return "%.1f KB" % (n / 1024.0)


def main() -> int:
    ap = argparse.ArgumentParser(description="انتشار محتوای تازهٔ مرور ژاپنی و بالا بردن نسخهٔ manifest")
    ap.add_argument("--source", help="پوشهٔ منبع محتوا (پیش‌فرض: mini-apps/nihongo-srs)")
    ap.add_argument("--bump", action="store_true", help="نسخه را حتی بدون تغییر محتوا یکی بالا ببر")
    ap.add_argument("--version", type=int, help="نسخهٔ دستی (مثلاً 5)")
    ap.add_argument("--dry-run", action="store_true", help="فقط گزارش؛ چیزی نوشته نمی‌شود")
    ap.add_argument("--no-sync-apk", action="store_true", help="محتوای اپ اندروید را به‌روز نکن")
    ap.add_argument("--with-index-from-source", action="store_true",
                    help="index.html مینی‌اپ را جای index.html بازطراحی‌شده بگذار (به‌طور پیش‌فرض لازم نیست)")
    args = ap.parse_args()

    src = find_source(args.source)
    missing = [f for f in CORE_FILES if not (src / f).exists()]
    if missing:
        sys.exit("این فایل‌ها در منبع نیستند: %s" % ", ".join(missing))

    lessons_mp3 = sorted(Path(p) for p in glob.glob(str(src / LESSON_PATTERN)))
    fonts = sorted(Path(p) for p in glob.glob(str(src / FONT_PATTERN)))
    if not lessons_mp3:
        sys.exit("هیچ فایل صوتی درسی (nosrat-*.mp3) در منبع نیست.")

    if not args.dry_run:
        DOCS_CONTENT.mkdir(parents=True, exist_ok=True)

    # ---------- ۱) کپی فایل‌های محتوا به docs/content ----------
    copied = []
    def copy_into(rel_name: str, src_path: Path, dest_dir: Path):
        dest = dest_dir / rel_name
        copied.append(rel_name)
        if args.dry_run:
            return
        if dest.exists() and dest.stat().st_size == src_path.stat().st_size and sha256_short(dest) == sha256_short(src_path):
            return  # یکسان است؛ دست نمی‌زنیم
        shutil.copy2(src_path, dest)

    for name in CORE_FILES:
        copy_into(name, src / name, DOCS_CONTENT)
    for p in fonts:
        copy_into(p.name, p, DOCS_CONTENT)
    for p in lessons_mp3:
        copy_into(p.name, p, DOCS_CONTENT)
    if args.with_index_from_source and (src / "index.html").exists():
        copy_into("index.html", src / "index.html", DOCS_CONTENT)

    # ---------- ۲) خواندن متن‌ها برای شمارش ----------
    words_text = (src / "words.js").read_text(encoding="utf-8")
    amap_text = (src / "audio-map.js").read_text(encoding="utf-8")
    lessons_text = (src / "nosrat-lessons.js").read_text(encoding="utf-8")

    n_words = count_words(words_text)
    n_clips = count_audio_clips(amap_text)
    lessons = parse_lessons(lessons_text)
    total_dur = sum(L["durationSec"] for L in lessons)

    # فقط درس‌هایی که فایل mp3‌شان واقعاً موجود است
    available = {p.name for p in lessons_mp3}
    for L in lessons:
        L["size"] = (src / L["file"]).stat().st_size if (src / L["file"]).exists() else 0
    lessons_missing = [L["file"] for L in lessons if L["file"] not in available]

    # ---------- ۳) ساخت manifest ----------
    manifest_path = DOCS_CONTENT / "manifest.json"
    old = {}
    if manifest_path.exists():
        try:
            old = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            old = {}

    files_now = [n for n in CORE_FILES] + [p.name for p in fonts] + [p.name for p in lessons_mp3]
    fingerprints, sizes = {}, {}
    for name in files_now:
        p = src / name
        fingerprints[name] = sha256_short(p)
        sizes[name] = p.stat().st_size

    old_fp = old.get("fingerprints") or {}
    changed_files = [n for n in files_now if old_fp.get(n) != fingerprints[n]]
    # فایل‌هایی که حذف شده‌اند هم تغییر محسوب می‌شوند
    removed_files = [n for n in old_fp if n not in fingerprints]

    old_version = int(old.get("version", 0) or 0)
    content_changed = bool(changed_files or removed_files or not old)
    if args.version is not None:
        version = int(args.version)
    elif content_changed or args.bump:
        version = old_version + 1
    else:
        version = old_version or 1
    if version < 1:
        version = 1

    now = datetime.now(TEHRAN).isoformat(timespec="seconds")
    prev_changelog = old.get("changelog") or ""
    if content_changed or args.bump or not prev_changelog:
        changelog = "انتشار محتوا: %d لغت، %d برش صدا، %d درس نصرت (%.0f دقیقه صوت) — %d فایل به‌روز شد" % (
            n_words, n_clips, len(lessons), total_dur / 60.0, len(changed_files) + len(removed_files)
        )
    else:
        changelog = prev_changelog

    manifest = {
        "name": "مرور ژاپنی",
        "version": version,
        "updatedAt": now,
        "changelog": changelog,
        "baseUrl": "content/",
        "wordsUrl": "words.js",
        "audioMapUrl": "audio-map.js",
        "audioUrl": "audio.mp3",
        "nosratLessonsUrl": "nosrat-lessons.js",
        "lessons": [
            {"n": L["n"], "title": L["title"], "file": L["file"], "durationSec": L["durationSec"], "size": L["size"]}
            for L in lessons
        ],
        "fonts": [p.name for p in fonts],
        "sizes": sizes,
        "fingerprints": fingerprints,
        "counts": {
            "words": n_words,
            "audioClips": n_clips,
            "lessons": len(lessons),
            "lessonAudioFiles": len(lessons_mp3),
            "totalDurationSec": round(total_dur, 1),
            "totalSizeKB": round(sum(sizes.values()) / 1024.0, 1),
        },
    }

    if not args.dry_run:
        manifest_path.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        # نسخهٔ سادهٔ متنی برای برچسب در README یا آمار
        (DOCS_CONTENT / "version.txt").write_text(
            "version=%d\nupdatedAt=%s\nwords=%d\nlessons=%d\n" % (version, now, n_words, len(lessons)),
            encoding="utf-8",
        )

    # ---------- ۴) کپی نهایی به دارایی‌های اپ اندروید ----------
    synced_apk = 0
    if not args.no_sync_apk and not args.dry_run:
        APK_ASSETS.mkdir(parents=True, exist_ok=True)
        for p in DOCS_CONTENT.iterdir():
            if p.is_file() and (p.name in files_now or p.name in ("index.html", "manifest.json")):
                target = APK_ASSETS / p.name
                if target.exists() and target.stat().st_size == p.stat().st_size and sha256_short(target) == sha256_short(p):
                    continue
                shutil.copy2(p, target)
                synced_apk += 1

    # ---------- ۵) گزارش ----------
    print("=" * 62)
    print("انتشار محتوای «مرور ژاپنی»")
    print("  منبع        :", src)
    print("  مقصد Pages  :", DOCS_CONTENT)
    print("  نسخهٔ محتوا  : %s -> %s%s" % (old_version or "-", version, "  (تغییر داشت)" if content_changed else "  (بدون تغییر)"))
    print("  زمان        :", now)
    print("  لغت‌ها      : %d" % n_words)
    print("  برش‌های صدا  : %d از %d لغت" % (n_clips, n_words))
    print("  درس‌ها      : %d درس، %d فایل mp3، حدود %.0f دقیقه" % (len(lessons), len(lessons_mp3), total_dur / 60.0))
    print("  فونت‌ها      : %d فایل" % len(fonts))
    if changed_files:
        print("  فایل‌های عوض‌شده: %s" % ", ".join(changed_files))
    if removed_files:
        print("  فایل‌های حذف‌شده: %s" % ", ".join(removed_files))
    if lessons_missing:
        print("  هشدار: برای این درس‌ها فایل mp3 موجود نیست:", ", ".join(lessons_missing))
    print("  حجم کل محتوا : %s" % human_kb(sum(sizes.values())))
    if synced_apk:
        print("  دارایی اپ اندروید: %d فایل کپی شد" % synced_apk)
    if args.dry_run:
        print("  (اجرای آزمایشی: چیزی نوشته نشد)")
    print("=" * 62)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
