#!/usr/bin/env python3
"""Add stable app descriptions and repository-file dates to F-Droid index-v2."""
import glob
import json
import re
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path("repo")
INCOMING = Path("incoming")
INDEX = REPO / "index-v2.json"

# Short card summaries shown by clients such as Flicky (localized F-Droid summary).
SUMMARIES = {
    "app.flicky": {
        "it-IT": "Client Android per esplorare e installare app dal repository DexTV.",
        "en-US": "Android client for browsing and installing apps from the DexTV repository.",
    },
    "com.lagradost.cloudstream3": {
        "it-IT": "App multimediale per cercare e riprodurre film e serie TV da sorgenti configurabili.",
        "en-US": "Media app for discovering and streaming movies and TV shows from configurable sources.",
    },
    "com.lagradost.cloudstream3.prerelease": {
        "it-IT": "Versione beta di CloudStream per cercare e riprodurre film e serie TV da sorgenti configurabili.",
        "en-US": "Beta version of CloudStream for discovering and streaming movies and TV shows from configurable sources.",
    },
    "com.cricfytv.sports": {
        "it-IT": "Sport e cricket in streaming.",
        "en-US": "Sports and cricket streaming.",
    },
    "it.mediaset.infinitytv": {
        "it-IT": "Programmi, film, serie TV e dirette Mediaset.",
        "en-US": "Mediaset shows, films, series and live channels.",
    },
    "com.spocky.projengmenu": {
        "it-IT": "Launcher alternativo personalizzabile per Android TV.",
        "en-US": "Customizable alternative launcher for Android TV.",
    },
    "it.rainet.androidtv": {
        "it-IT": "Dirette Rai e contenuti on demand.",
        "en-US": "Live Rai channels and on-demand content.",
    },
    "pl.solidexplorer2": {
        "it-IT": "File manager con doppio pannello e supporto cloud.",
        "en-US": "Dual-pane file manager with cloud support.",
    },
    "com.cxinventor.file.explorer": {
        "it-IT": "Gestisci file locali e di rete in modo semplice.",
        "en-US": "Easily manage local and network files.",
    },
    "com.rosan.installer.x.revived": {
        "it-IT": "Installa e gestisci file APK su Android.",
        "en-US": "Install and manage APK files on Android.",
    },
    "com.wolf.google.lm": {
        "it-IT": "Gestisci il launcher predefinito di Android TV.",
        "en-US": "Manage the default launcher on Android TV.",
    },
    "com.newapp.live": {
        "it-IT": "Sport in streaming.",
        "en-US": "Media app for video playback.",
    },
    "org.smarttube.stable": {
        "it-IT": "Client YouTube per Android TV.",
        "en-US": "YouTube client for Android TV.",
    },
    "com.s0und.s0undtv": {
        "it-IT": "Client Twitch per Android TV, con versioni Stable e Beta.",
        "en-US": "Twitch client for Android TV, with Stable and Beta versions.",
    },
}

# Full app descriptions are published as localized F-Droid metadata.
DESCRIPTIONS = {
    "app.flicky": {
        "it-IT": "Flicky è un client Android per repository compatibili con F-Droid. Consente di consultare il catalogo delle applicazioni, visualizzare le informazioni e le versioni disponibili, installare le app e ricevere gli aggiornamenti dai repository configurati, incluso DexTV.",
        "en-US": "Flicky is an Android client for F-Droid-compatible repositories. It lets you browse app catalogs, view app details and available versions, install apps, and receive updates from configured repositories, including DexTV.",
    },
    "com.lagradost.cloudstream3": {
        "it-IT": "CloudStream è un'app multimediale open source che permette di cercare e riprodurre film e serie TV tramite estensioni o sorgenti configurabili. Include ricerca dei contenuti, lettore video integrato e gestione dei preferiti.",
        "en-US": "CloudStream is an open-source media app for discovering and streaming movies and TV shows through configurable extensions or sources. It includes content search, a built-in video player and favorites management.",
    },
    "com.lagradost.cloudstream3.prerelease": {
        "it-IT": "CloudStream Beta è la versione di anteprima di CloudStream. Permette di provare in anticipo le novità dell'app per cercare e riprodurre film e serie TV tramite estensioni o sorgenti configurabili.",
        "en-US": "CloudStream Beta is the preview version of CloudStream. It provides early access to features for discovering and streaming movies and TV shows through configurable extensions or sources.",
    },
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
    "org.smarttube.stable": {
        "it-IT": "SmartTube è un client multimediale open source per Android TV e TV box, con interfaccia ottimizzata per il telecomando, riproduzione fino a 8K, HDR e 60 fps, controllo della velocità, chat live e integrazione SponsorBlock. Non richiede Google Play Services.",
        "en-US": "SmartTube is an open-source media client for Android TV and TV boxes, with a remote-friendly interface, playback up to 8K, HDR and 60 fps, speed controls, live chat and SponsorBlock integration. Google Play Services are not required.",
    },
    "com.s0und.s0undtv": {
        "it-IT": "S0undTV è un client alternativo per guardare le dirette Twitch su Android TV, con chat ed emote BTTV, FFZ e 7TV, ricerca e riproduzione VOD, picture-in-picture, anteprima delle dirette, gestione dei canali seguiti e personalizzazione della chat. Nel repository sono disponibili sia la versione Stable sia la Beta, selezionabili dalla sezione versioni di Flicky.",
        "en-US": "S0undTV is an alternative Twitch client for Android TV, with chat and BTTV, FFZ and 7TV emotes, VOD search and playback, picture-in-picture, live previews, followed-channel management and chat customization. Both Stable and Beta builds are available in the repository and can be selected from Flicky’s versions section.",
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


def google_play_app_details(package):
    """Return the app title, short summary and full description from Google Play."""
    url = "https://play.google.com/store/apps/details?id=" + package + "&hl=it&gl=it"
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
            "Accept-Language": "it-IT,it;q=0.9,en;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            html = response.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"INFO: Google Play metadata unavailable for {package}: {exc}")
        return {}

    def extract(patterns):
        for pattern in patterns:
            match = re.search(pattern, html, re.IGNORECASE | re.DOTALL)
            if match:
                value = re.sub(r"<[^>]+>", " ", match.group(1))
                value = re.sub(r"\s+", " ", value)
                value = value.replace("&amp;", "&").replace("&quot;", '"').replace("&#39;", "'")
                value = value.replace("\u003c", "<").replace("\u003e", ">").strip()
                if value:
                    return value
        return None

    title = extract([
        r'<meta\s+property=["\']og:title["\']\s+content=["\'](.*?)["\']',
        r'<meta\s+content=["\'](.*?)["\']\s+property=["\']og:title["\']',
    ])
    description = extract([
        r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']',
        r'<meta\s+content=["\'](.*?)["\']\s+name=["\']description["\']',
    ])
    # The Play page description is the app's own published description, not a
    # repository placeholder. Keep it bounded and strip common page suffixes.
    if description:
        description = re.sub(r"\s*[-|]\s*App su Google Play.*$", "", description, flags=re.IGNORECASE)
        description = description[:5000].strip()
    return {"name": title, "description": description}


def google_play_author(package):
    """Return the developer name published by Google Play, if available."""
    url = "https://play.google.com/store/apps/details?id=" + package + "&hl=en&gl=us"
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            html = response.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"INFO: Google Play author unavailable for {package}: {exc}")
        return None

    patterns = [
        r"""<a[^>]+href=["'][^"']*/store/apps/dev\?id=[^"']*["'][^>]*>(.*?)</a>""",
        r'"author"\s*:\s*\{[^{}]*"name"\s*:\s*"([^"]+)"',
    ]
    for pattern in patterns:
        match = re.search(pattern, html, re.IGNORECASE | re.DOTALL)
        if match:
            value = re.sub(r"<[^>]+>", " ", match.group(1))
            value = re.sub(r"\s+", " ", value)
            value = value.replace("&amp;", "&").replace("&#39;", "'").strip()
            if value and len(value) <= 120:
                return value
    print(f"INFO: Google Play page has no readable developer label for {package}.")
    return None

def apk_embedded_author(apk, aapt):
    """Use APK metadata only when it explicitly declares an author/developer."""
    try:
        output = subprocess.run(
            [aapt, "dump", "xmltree", str(apk), "AndroidManifest.xml"],
            check=True, capture_output=True, text=True,
        ).stdout
    except (subprocess.CalledProcessError, OSError) as exc:
        print(f"INFO: APK author metadata unavailable in {apk.name}: {exc}")
        return None

    lines = output.splitlines()
    for index, line in enumerate(lines):
        if not re.search(r"meta-data", line, re.IGNORECASE):
            continue
        window = "\n".join(lines[index:index + 5])
        name = re.search(r'android:name[^=]*=\s*"([^"]+)"', window, re.IGNORECASE)
        value = re.search(r'android:value[^=]*=\s*"([^"]+)"', window, re.IGNORECASE)
        if name and value and re.search(r"(author|developer|publisher)", name.group(1), re.IGNORECASE):
            candidate = value.group(1).strip()
            if candidate and len(candidate) <= 120:
                return candidate
    return None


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
    apk_by_package = {}
    for apk in sorted(REPO.glob("*.apk")):
        try:
            package = package_id(apk, aapt)
            apk_by_package.setdefault(package, apk)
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
        if package in SUMMARIES:
            metadata["summary"] = SUMMARIES[package]
            changed += 1
        if package in DESCRIPTIONS:
            metadata["description"] = DESCRIPTIONS[package]
            changed += 1
        # Fill missing app-specific metadata from the app's Google Play listing.
        # Never invent a generic description: if no trustworthy source exists,
        # leave the field absent and report it in the build log.
        def has_localized_text(value):
            if isinstance(value, str):
                return bool(value.strip())
            if isinstance(value, dict):
                return any(isinstance(v, str) and v.strip() for v in value.values())
            return False

        play_details = {}
        if not has_localized_text(metadata.get("summary")) or not has_localized_text(metadata.get("description")):
            play_details = google_play_app_details(package)

        if not has_localized_text(metadata.get("name")) and play_details.get("name"):
            metadata["name"] = {"it-IT": play_details["name"]}
            changed += 1

        if not has_localized_text(metadata.get("summary")) and play_details.get("description"):
            # Google Play exposes a concise listing description; use it as the
            # summary too, while the full text remains available as description.
            summary = play_details["description"].split(". ", 1)[0].strip()
            metadata["summary"] = {"it-IT": summary[:200]}
            changed += 1

        if not has_localized_text(metadata.get("description")) and play_details.get("description"):
            metadata["description"] = {"it-IT": play_details["description"]}
            changed += 1

        if not has_localized_text(metadata.get("summary")) or not has_localized_text(metadata.get("description")):
            missing_fields = []
            if not has_localized_text(metadata.get("summary")):
                missing_fields.append("summary")
            if not has_localized_text(metadata.get("description")):
                missing_fields.append("description")
            print(f"WARNING: {package}: app-specific {' and '.join(missing_fields)} unavailable; left unset.")

        # Google Play is authoritative for the displayed developer name.
        # Fall back only to an explicit author/developer value in the APK.
        author = google_play_author(package)
        if not author and package in apk_by_package:
            author = apk_embedded_author(apk_by_package[package], aapt)
            if author:
                print(f"INFO: APK-declared author used for {package}: {author}")
        if author:
            metadata["authorName"] = author
            changed += 1
        elif not metadata.get("authorName") or metadata.get("authorName") == "Unknown":
            metadata.pop("authorName", None)
            print(f"INFO: no verified author for {package}; omitted authorName.")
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
    missing = sorted((set(DESCRIPTIONS) | set(SUMMARIES)) - set(packages))
    print(f"Enriched {changed} app metadata fields in index-v2.json.")
    if missing:
        print("INFO: no current index entry for curated package(s): " + ", ".join(missing))

if __name__ == "__main__":
    main()
