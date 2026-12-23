#!/usr/bin/env python3
"""Add stable app descriptions and repository-file dates to F-Droid index-v2."""
import glob
import json
import re
import subprocess
from pathlib import Path

REPO = Path("repo")
INCOMING = Path("incoming")
INDEX = REPO / "index-v2.json"

# Curated descriptions are published as localized F-Droid metadata.
DESCRIPTIONS = {
    "com.cricfytv.sports": {
        "it-IT": "CRICFy TV è un'app dedicata ai contenuti sportivi e al cricket.",
        "en-US": "CRICFy TV is an app dedicated to sports content, with a focus on cricket.",
    },
    "it.mediaset.infinitytv": {
        "it-IT": "Mediaset Infinity permette di guardare programmi, fiction, film, serie TV e le dirette dei canali Mediaset.",
        "en-US": "Mediaset Infinity offers on-demand shows, movies and series, as well as live Mediaset channels.",
    },
    "com.spocky.projengmenu": {
        "it-IT": "Projectivy Launcher è una schermata iniziale alternativa per Android TV, con personalizzazione dell'interfaccia, delle app e delle scorciatoie.",
        "en-US": "Projectivy Launcher is an alternative Android TV home screen with customizable layouts, apps and shortcuts.",
    },
    "it.rainet.androidtv": {
        "it-IT": "RaiPlay permette di guardare in diretta i canali Rai e rivedere programmi, fiction, film e altri contenuti on demand.",
        "en-US": "RaiPlay lets you watch Rai channels live and stream programmes, series, films and other on-demand content.",
    },
    "pl.solidexplorer2": {
        "it-IT": "Solid Explorer è un file manager con doppio pannello, gestione degli archivi e accesso a file locali, di rete e cloud.",
        "en-US": "Solid Explorer is a file manager with a dual-pane layout, archive handling and access to local, network and cloud files.",
    },
    "com.cxinventor.file.explorer": {
        "it-IT": "Cx File Explorer è un file manager per esplorare, organizzare, condividere e gestire file locali e di rete.",
        "en-US": "Cx File Explorer helps browse, organize, share and manage local and network files.",
    },
    "com.rosan.installer.x.revived": {
        "it-IT": "InstallerX Revived è un programma di installazione per Android che aiuta a installare e gestire i file APK.",
        "en-US": "InstallerX Revived is an Android installer for installing and managing APK files.",
    },
    "com.wolf.google.lm": {
        "it-IT": "Launcher Manager permette di gestire il launcher predefinito su Android TV e scegliere una schermata iniziale alternativa.",
        "en-US": "Launcher Manager lets you manage the default launcher on Android TV and choose an alternative home screen.",
    },
    "com.newapp.live": {
        "it-IT": "TFlix è un'app multimediale per accedere ai contenuti video disponibili tramite il servizio.",
        "en-US": "TFlix is a media app for accessing video content provided through its service.",
    },
}

def aapt_path():
    candidates = sorted(glob.glob("/usr/local/lib/android/sdk/build-tools/*/aapt"))
    if not candidates:
        raise SystemExit("Android aapt not found; cannot safely map APK files to package IDs.")
    return candidates[-1]

def package_id(apk, aapt):
    result = subprocess.run(
        [aapt, "dump", "badging", str(apk)],
        check=True, capture_output=True, text=True,
    )
    match = re.search(r"^package: name='([^']+)'", result.stdout, re.MULTILINE)
    if not match:
        raise RuntimeError(f"Package ID not found in {apk.name}")
    return match.group(1)

def git_dates(path):
    rel = path.as_posix()
    result = subprocess.run(
        ["git", "log", "--follow", "--format=%ct", "--", rel],
        capture_output=True, text=True, check=False,
    )
    values = [int(line) for line in result.stdout.splitlines() if line.strip().isdigit()]
    if values:
        # git log is newest first; oldest is the first repository addition.
        return min(values), max(values)
    # Release APKs are assigned their release publication time during import.
    stamp = int(path.stat().st_mtime)
    return stamp, stamp

def main():
    if not INDEX.is_file():
        raise SystemExit("repo/index-v2.json is missing.")
    aapt = aapt_path()
    dates_by_package = {}
    for apk in sorted(REPO.glob("*.apk")):
        try:
            package = package_id(apk, aapt)
            source = INCOMING / apk.name
            added, updated = git_dates(source if source.is_file() else apk)
        except Exception as exc:
            print(f"WARNING: metadata/date skipped for {apk.name}: {exc}")
            continue
        current = dates_by_package.setdefault(package, [added, updated])
        current[0] = min(current[0], added)
        current[1] = max(current[1], updated)

    index = json.loads(INDEX.read_text(encoding="utf-8"))
    packages = index.get("packages", {})
    changed = 0
    for package, record in packages.items():
        metadata = record.setdefault("metadata", {})
        if package in DESCRIPTIONS:
            metadata["description"] = DESCRIPTIONS[package]
            changed += 1
        if package in dates_by_package:
            added, updated = dates_by_package[package]
            # F-Droid index-v2 timestamps are Unix milliseconds.
            metadata["added"] = added * 1000
            metadata["lastUpdated"] = updated * 1000
            changed += 1

    INDEX.write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    missing = sorted(set(DESCRIPTIONS) - set(packages))
    print(f"Enriched {changed} app metadata fields in index-v2.json.")
    if missing:
        print("INFO: no current index entry for curated package(s): " + ", ".join(missing))

if __name__ == "__main__":
    main()
