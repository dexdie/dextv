# DexTV

Personal F-Droid-compatible APK repository for Android TV, consumed by Flicky.

## How it works

1. Upload APK files to `incoming/` or attach them to a published GitHub Release.
2. GitHub Actions runs `fdroidserver`, creates missing metadata and signs the repository index.
3. The generated repository is published through GitHub Pages under `/repo/`.
4. Add this repository URL to Flicky on the Android TV:

   `https://dexdie.github.io/dextv/repo`

## One-time setup

### 1. Create and back up the signing keystore

On a Windows PC with Java `keytool` available, open PowerShell and run:

```powershell
$keyPassword = Read-Host "Choose a strong keystore password"
keytool -genkeypair -v -keystore .\dextv-keystore.jks -storetype JKS -alias dextv -keyalg RSA -keysize 4096 -validity 10000 -storepass $keyPassword -keypass $keyPassword -dname "CN=DexTV, O=dexdie"
[Convert]::ToBase64String([IO.File]::ReadAllBytes(".\dextv-keystore.jks")) | Set-Clipboard
```

Keep a secure backup of `dextv-keystore.jks` and remember the password. **Never commit the keystore or password to this public repository.** Losing the keystore means the repository signing identity cannot be preserved.

### 2. Add GitHub Actions secrets

In this repository, open **Settings → Secrets and variables → Actions → New repository secret** and create:

- `FDROID_KEYSTORE_BASE64`: paste the Base64 value copied to the clipboard.
- `FDROID_KEYSTORE_PASSWORD`: enter the same password used above.

### 3. Enable GitHub Pages

Open **Settings → Pages** and set **Build and deployment → Source** to **GitHub Actions**.

### 4. Publish the first APK

Upload one or more APK files into `incoming/`. The workflow runs automatically. You can also start it manually from **Actions → Build and publish DexTV F-Droid repository → Run workflow**.

After a successful run, the repository URL is:

`https://dexdie.github.io/dextv/repo`

## Upload large APKs with GitHub Releases

Use Releases for APK files that are too large to upload into the Git repository (for example, files over 25 MB). This works from the GitHub mobile website/app as well:

1. Open [DexTV Releases](https://github.com/dexdie/dextv/releases).
2. Choose **Create a new release** (or **Draft a new release**).
3. Enter a new, unique tag, for example `apk-archive-1`, and a title such as `APK archive 1`.
4. Attach the APK file in the release assets area. The filename must end in `.apk`.
5. Publish the release.

When the release is published, the DexTV workflow automatically downloads APK assets from published releases, adds them to the build temporarily, and regenerates the F-Droid index. It does not commit those large APKs into the Git repository. The import checks SHA-256 hashes to avoid indexing the same APK twice.

**Important:** only published releases are imported; a draft is not enough. If you add an APK to a release that was already published, start a manual rebuild from **Actions → Build and publish DexTV F-Droid repository → Run workflow** so the new asset is picked up.

## Updating apps

Upload a newer APK for the same application into `incoming/` or attach it to a new GitHub Release. Android can update an existing installation only if the APK has the same application ID and signing certificate, and a higher version code.

## Visibility

This GitHub repository and the published APK repository are public. Anyone who knows the URL can download the APK files. Do not upload private or confidential apps.

## Important

F-Droid repository signing is separate from the APK's own developer signature. This repository does not re-sign APKs; it signs the repository index only.
