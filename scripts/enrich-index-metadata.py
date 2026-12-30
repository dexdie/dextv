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
        "it-IT": "Esplora e installa app dal repository DexTV.",
        "en-US": "Browse and install apps from the DexTV repository.",
    },
    "com.lagradost.cloudstream3": {
        "it-IT": "Cerca e guarda film e serie TV.",
        "en-US": "Find and watch movies and TV shows.",
    },
    "com.lagradost.cloudstream3.prerelease": {
        "it-IT": "Cerca e guarda film e serie TV. (versione Beta)",
        "en-US": "Find and watch movies and TV shows. (Beta version)",
    },
    "com.cricfytv.sports": {
        "it-IT": "Sport e cricket in streaming.",
        "en-US": "Sports and cricket streaming.",
    },
    "com.sportzx.live": {
        "it-IT": "Sport in diretta e canali sportivi.",
        "en-US": "Live sports and sports channels.",
    },
    "it.mediaset.infinitytv": {
        "it-IT": "Programmi, film, serie TV e dirette Mediaset, senza pubblicità.",
        "en-US": "Mediaset shows, films, series and live channels, ad-free.",
    },
    "com.spocky.projengmenu": {
        "it-IT": "Launcher alternativo personalizzabile.",
        "en-US": "Customizable alternative launcher.",
    },
    "it.rainet.androidtv": {
        "it-IT": "Programmi, film, serie TV e dirette Rai, senza pubblicità.",
        "en-US": "Rai shows, films, series and live channels, ad-free.",
    },
    "pl.solidexplorer2": {
        "it-IT": "File manager con doppio pannello e supporto cloud.",
        "en-US": "Dual-pane file manager with cloud support.",
    },
    "com.cxinventor.file.explorer": {
        "it-IT": "Gestisci file locali e di rete.",
        "en-US": "Easily manage local and network files.",
    },
    "com.rosan.installer.x.revived": {
        "it-IT": "Installa e gestisci file APK su Android.",
        "en-US": "Install and manage APK files on Android.",
    },
    "com.wolf.google.lm": {
        "it-IT": "Gestisci il launcher predefinito su Android TV.",
        "en-US": "Manage the default launcher on Android TV.",
    },
    "com.newapp.live": {
        "it-IT": "Sport in streaming.",
        "en-US": "Media app for video playback.",
    },
    "org.smarttube.stable": {
        "it-IT": "Client YouTube senza pubblicità.",
        "en-US": "Ad-free YouTube client.",
    },
    "com.s0und.s0undtv": {
        "it-IT": "Client Twitch senza pubblicità.",
        "en-US": "Ad-free Twitch client.",
    },
}

# Full app descriptions are published as localized F-Droid metadata.
DESCRIPTIONS = {
    "app.flicky": {
        "it-IT": "Flicky permette di consultare i cataloghi dei repository compatibili con F-Droid, visualizzare le informazioni e le versioni disponibili, installare le app e ricevere gli aggiornamenti dai repository configurati, incluso DexTV.",
        "en-US": "Flicky lets you browse catalogs from F-Droid-compatible repositories, view app details and available versions, install apps, and receive updates from configured repositories, including DexTV.",
    },
    "com.lagradost.cloudstream3": {
        "it-IT": "CloudStream è un'app open source che permette di cercare e riprodurre film e serie TV. Include ricerca dei contenuti, lettore video integrato e gestione dei preferiti.",
        "en-US": "CloudStream is an open-source app for discovering and streaming movies and TV shows. It includes content search, a built-in video player and favorites management.",
    },
    "com.lagradost.cloudstream3.prerelease": {
        "it-IT": "CloudStream è un'app open source che permette di cercare e riprodurre film e serie TV. Include ricerca dei contenuti, lettore video integrato e gestione dei preferiti. (versione Beta)",
        "en-US": "CloudStream is an open-source app for discovering and streaming movies and TV shows. It includes content search, a built-in video player and favorites management. (Beta version)",
    },
    "com.cricfytv.sports": {
        "it-IT": "CRICFy TV è un'app dedicata ai contenuti sportivi e al cricket.",
        "en-US": "CRICFy TV is an app dedicated to sports content, with a focus on cricket.",
    },
    "com.sportzx.live": {
        "it-IT": "SportzX permette di seguire eventi sportivi in diretta e consultare canali dedicati a calcio, motori, sport da combattimento, basket e altre discipline. Include sezioni per eventi live e contenuti sportivi.",
        "en-US": "SportzX lets users follow live sporting events and browse channels covering football, motorsports, combat sports, basketball and other disciplines. It includes sections for live events and sports content.",
    },
    "it.mediaset.infinitytv": {
        "it-IT": "Mediaset Infinity permette di guardare in diretta i canali Mediaset e rivedere programmi, fiction, film e serie TV on demand, senza pubblicità.",
        "en-US": "Mediaset Infinity lets you watch Mediaset channels live and stream shows, series, films and other on-demand content, ad-free.",
    },
    "com.spocky.projengmenu": {
        "it-IT": "Projectivy Launcher è una schermata iniziale alternativa, con personalizzazione dell'interfaccia, delle app e delle scorciatoie.",
        "en-US": "Projectivy Launcher is an alternative home screen with customizable layouts, apps and shortcuts.",
    },
    "it.rainet.androidtv": {
        "it-IT": "RaiPlay permette di guardare in diretta i canali Rai e rivedere programmi, fiction, film e serie TV on demand, senza pubblicità.",
        "en-US": "RaiPlay lets you watch Rai channels live and stream shows, series, films and other on-demand content, ad-free.",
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
        "it-IT": "SmartTube è un client multimediale open source per TV box, con interfaccia ottimizzata per il telecomando, riproduzione fino a 8K, HDR e 60 fps, controllo della velocità, chat live e integrazione SponsorBlock. Non richiede Google Play Services e offre un'esperienza senza pubblicità.",
        "en-US": "SmartTube is an open-source media client for TV boxes, with a remote-friendly interface, playback up to 8K, HDR and 60 fps, speed controls, live chat and SponsorBlock integration. Google Play Services are not required, and the app provides an ad-free experience.",
    },
    "com.s0und.s0undtv": {
        "it-IT": "S0undTV è un client alternativo per guardare le dirette Twitch, con chat ed emote BTTV, FFZ e 7TV, ricerca e riproduzione VOD, picture-in-picture, anteprima delle dirette, gestione dei canali seguiti e personalizzazione della chat. L'app offre un'esperienza senza pubblicità.",
        "en-US": "S0undTV is an alternative Twitch client, with chat and BTTV, FFZ and 7TV emotes, VOD search and playback, picture-in-picture, live previews, followed-channel management and chat customization. The app provides an ad-free experience.",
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
        return min(values), max(values)
    stamp = int(path.stat().st_mtime)
    return stamp, stamp

def infer_platform(*values):
    combined = " ".join(
        text for value in values
        for text in (value.values() if isinstance(value, dict) else [value])
        if isinstance(text, str)
    )
    has_fire = re.search(r"(?i)fire\s*os", combined) is not None
    has_android_tv = re.search(r"(?i)android tv", combined) is not None
    if has_fire and has_android_tv:
        return "Fire OS, Android TV"
    if has_fire:
        if re.search(r"(?i)fire\s*os\s*6\s*(?:e|,)\s*7", combined):
            return "Fire OS 6, 7"
        return "Fire OS"
    if has_android_tv:
        return "Android TV"
    return "Fire OS, Android TV"


def normalize_punctuation(text):
    """Remove invisible separators and whitespace immediately before punctuation."""
    # Some metadata sources can contain non-breaking or zero-width separators.
    text = text.replace("\u200b", "").replace("\u2060", "").replace("\ufeff", "")
    return re.sub(r"\s+([.!?])", r"\1", text.strip())


def extract_trailing_note(text):
    """Separate a trailing parenthesized platform/version note from its text."""
    match = re.search(r"\s*\(([^()]*)\)\s*$", text)
    if not match:
        return text, None

    note = match.group(1).strip()
    if re.search(r"(?i)\b(android tv|fire\s*os)\b", note):
        return text[:match.start()].rstrip(), None
    if re.search(r"(?i)\b(versione|version|stable|beta|stabile)\b", note):
        return text[:match.start()].rstrip(), note
    return text, None


def remove_platform_mentions(text):
    """Remove inline and trailing platform labels before adding the canonical suffix."""
    platform_pattern = (
        r"(?:android tv|fire\s*os(?:\s*\d+(?:\s*(?:e|,)\s*\d+)*)?)"
    )
    text = re.sub(
        rf"(?i)\b(?:su|on|per|for)\s+{platform_pattern}", "", text
    )
    text = re.sub(rf"(?i)\bsolo\s+{platform_pattern}", "", text)
    text = re.sub(
        rf"(?i)\s*[-–—:]?\s*(?:solo\s+)?{platform_pattern}"
        rf"(?:\s*(?:e|,|\+)\s*{platform_pattern})?\s*$",
        "",
        text,
    )
    return text.strip()


def add_platform_label(value, platform):
    """Apply version and platform labels with one consistent punctuation pass."""
    if isinstance(value, dict):
        return {
            locale: add_platform_label(text, platform)
            for locale, text in value.items()
        }
    if not isinstance(value, str):
        return value

    text, version_note = extract_trailing_note(normalize_punctuation(value))
    text = remove_platform_mentions(text)

    if version_note:
        # Keep the original terminal punctuation after the version note.
        terminal_punctuation = text[-1] if text.endswith((".", "!", "?")) else ""
        text = text.rstrip(".!? ")
        text = f"{text} - {version_note}{terminal_punctuation}"

    # Final normalization happens after every transformation and before suffixing.
    text = normalize_punctuation(text)

    if platform == "Fire OS, Android TV":
        return text
    return f"{text} ({platform})"

def main():
    if not INDEX.is_file():
        raise SystemExit("repo/index-v2.json is missing.")
    aapt = aapt_path()
    dates_by_package = {}
    apk_by_package = {}
    platforms_by_package = {}
    for apk in sorted(REPO.glob("*.apk")):
        try:
            package = package_id(apk, aapt)
            apk_by_package.setdefault(package, apk)
            if apk.name == "SportzX_v3.2_No_Ads_apkmb.com.apk":
                platforms_by_package[package] = "Fire OS, Android TV"
            elif apk.name == "RaiPlay-v5.0.1-ajstrick81_Patches-v1.63.2.apk":
                platforms_by_package[package] = "Android TV"
            elif apk.name == "LM (ATV) - 1.0.4.apk" or apk.name == "tflix_v3.0.apk":
                platforms_by_package[package] = "Android TV"
            elif apk.name == "LM Mini v2.apk":
                platforms_by_package[package] = "Fire OS 6, 7"
            if apk.name == "LM Mini v2.apk":
                SUMMARIES[package] = {
                    "it-IT": "Gestisci il launcher predefinito su Fire OS 6 e 7.",
                    "en-US": "Manage the default launcher on Fire OS 6 and 7.",
                }
                DESCRIPTIONS[package] = {
                    "it-IT": "Launcher Manager permette di gestire il launcher predefinito su Fire OS 6 e 7 e scegliere una schermata iniziale alternativa.",
                    "en-US": "Launcher Manager lets you manage the default launcher on Fire OS 6 and 7 and choose an alternative home screen.",
                }
            if apk.name == "tflix_v3.0.apk":
                SUMMARIES[package] = {
                    "it-IT": "Sport in streaming.",
                    "en-US": "Media app for video playback.",
                }
                DESCRIPTIONS[package] = {
                    "it-IT": "TFlix è un'app multimediale per accedere ai contenuti video disponibili tramite il servizio.",
                    "en-US": "TFlix is a media app for accessing video content provided through its service.",
                }
            elif apk.name == "TFLIX_v4.0_Premium_apkmb.com.apk":
                SUMMARIES[package] = {
                    "it-IT": "Sport in streaming.",
                    "en-US": "Media app for video playback.",
                }
                DESCRIPTIONS[package] = {
                    "it-IT": "TFlix è un'app multimediale per accedere ai contenuti video disponibili tramite il servizio.",
                    "en-US": "TFlix is a media app for accessing video content provided through its service.",
                }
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

        platform = platforms_by_package.get(package) or infer_platform(metadata.get("summary"), metadata.get("description"))
        # Every app must have both localized texts; never publish an incomplete record.
        for field in ("summary", "description"):
            value = metadata.get(field)
            if not has_localized_text(value):
                raise SystemExit(
                    f"{package}: required {field} is missing; add curated metadata before publishing."
                )
            metadata[field] = add_platform_label(value, platform)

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
