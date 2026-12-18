# Static Reverse-Engineering Report: TikTok Android (`com.zhiliaoapp.musically`) — BLOCKED

**Status:** `BLOCKED` (Stop condition triggered: download blocked on all three authorized sources after 2 attempts each; no mod sites used; no anti-bot/CAPTCHA/Turnstile bypass attempted.)  
**Date (UTC):** 2026-12-18  
**Target Package:** `com.zhiliaoapp.musically` (TikTok Android v47.9.3, or closest 47.9.x / 48.x)  
**Acquired Binary:** `NONE`  
**APK Version:** `UNKNOWN`  
**SHA-256:** `UNKNOWN`  
**File Size:** `UNKNOWN`  
**Developer Signature / Cert Subject & Fingerprint:** `UNKNOWN`

---

## 1. Stop Condition & Acquisition Log

All three authorized sources (APKMirror, APKPure, Uptodown) blocked programmatic download behind Cloudflare anti-bot challenges or Cloudflare Turnstile. No mod sites or unauthorized mirrors were queried, and no CAPTCHA/anti-bot/Turnstile bypass was attempted.

### Source 1: APKMirror (2 attempts — BLOCKED)

| Attempt | URL | Method / UA | HTTP Status | Exact Error / Gate |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `https://www.apkmirror.com/apk/tiktok-pte-ltd/tik-tok-including-musical-ly/tiktok-47-9-3-release/tiktok-47-9-3-2-android-apk-download/` | `curl` (default UA) | `403 Forbidden` | `Server: cloudflare`, `Cf-Mitigated: challenge`, `CF-RAY: a6bb31e01cd3488a-MIA`, HTML `<title>Just a moment...</title>` (`https://challenges.cloudflare.com`) |
| 2 | `https://www.apkmirror.com/apk/tiktok-pte-ltd/tik-tok-including-musical-ly/tiktok-47-9-3-release/` | `curl` (Chrome/120 Linux UA) | `403 Forbidden` | `Server: cloudflare`, `Cf-Mitigated: challenge`, `CF-RAY: a6bb32b11ef253f5-MIA`, HTML Cloudflare challenge (`https://challenges.cloudflare.com`) |

### Source 2: APKPure (2 attempts — BLOCKED)

| Attempt | URL | Method / UA | HTTP Status | Exact Error / Gate |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `https://apkpure.com/tiktok-app/com.zhiliaoapp.musically/download/47.9.3` | `curl` (default UA) | `403 Forbidden` | `Server: cloudflare`, `Cf-Mitigated: challenge`, `CF-RAY: a6bb31d72dcdd829-LAX`, HTML `<title>Just a moment...</title>` (`https://challenges.cloudflare.com`) |
| 2 | `https://d.apkpure.com/b/XAPK/com.zhiliaoapp.musically?versionCode=2024709030` | `curl` (default UA, direct CDN URL) | `403 Forbidden` | `Server: cloudflare`, `Cf-Mitigated: challenge`, `CF-RAY: a6bb32a7ad2bab5c-IAD`, Cloudflare challenge (`https://challenges.cloudflare.com`) |

### Source 3: Uptodown (2 download attempts — BLOCKED)

*Discovery note:* `GET https://tiktok.en.uptodown.com/android/versions` returned `404 Not Found` (`Via: 1.1 varnish`) with default `curl` UA, and `200 OK` with a standard Chrome Linux UA, confirming Uptodown lists TikTok `47.9.3` (`xapk`, `data-version-id="1243881481"`, Nov 25, 2026) and latest `48.2.3` (`data-version-id="1250608619"`, Dec 11, 2026).

| Attempt | URL | Method / UA | HTTP Status | Exact Error / Gate |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `https://tiktok.en.uptodown.com/android/download/1243881481` (v47.9.3, 422.86 MB XAPK) | `urllib` (Chrome/120 Linux UA) | `200 OK` (HTML only; no download URL) | Download gated by Cloudflare Turnstile: `#detail-download-button` (`data-app-id="150731" data-file-id="1243881481" data-only-xapk="1"`) contains no `data-url`. Page embeds `<div id="download-turnstile-widget" data-sitekey="0x4AAAAAAD1v848b_gRQOB8P">` and loads `https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=onDownloadTurnstileAPILoaded`. Verified in `https://stc.utdstc.com/1797504338855/download.js` that clicking download requires solving Turnstile (`window.turnstile.execute(...)` -> `status: "solved"`) to submit `POST /ajax/app/150731/file/1243881481/download-url` with `{token, onlyXapk}` before receiving the `https://dw.uptodown.com/dwn/...` URL. |
| 2 | `https://tiktok.en.uptodown.com/android/download` (v48.2.3 fallback) | `urllib` (Chrome/120 Linux UA) | `200 OK` (HTML only; no download URL) | Identical Cloudflare Turnstile gate: `#detail-download-button` (`data-app-id="150731" data-file-id="1250608619" data-only-xapk="0"`) with no `data-url` and `<div id="download-turnstile-widget" data-sitekey="0x4AAAAAAD1v848b_gRQOB8P">`. |

---

## 2. Targeted String & DEX Sweep

**Search Method & Coverage:** Not executed (`0` DEX files, `0` native `.so` libraries, `0` asset files scanned) because no APK/XAPK binary could be acquired from any authorized source.

All 17 required target identifiers remain `UNKNOWN`:
`lie_down_percent`, `walking_percent`, `static_percent`, `by_car_percent`, `har_predict`, `real_time_client_info`, `play_time_predict`, `ActivityPrediction`, `HandednessPrediction`, `enhance_drowsy`, `lost_focus`, `live_pull`, `rec_skip`, `rec_finish`, `rec_like`, `rec_follow`, `raw_keyword`.

---

## 3. On-Device Model Census

- **Count:** `UNKNOWN` (`0` files inspected; no APK/XAPK acquired).
- **Planned Counting Rule (not yet executed):** Enumerate all `.model`, `.tflite`, `.onnx`, `.bin`, `.param`, and ByteNN-referenced asset entries inside the base APK and split APKs; deduplicate identical payloads by SHA-256; filter out non-ML binary blobs (e.g., ICU data, lookup tables, shaders, fonts) by header/magic bytes, directory path, or ByteNN/inference loader cross-reference; report distinct model count separately from raw asset file count.

---

## 4. Sensor, Telemetry Surface & AndroidManifest Permissions

- **AndroidManifest Permissions:** `UNKNOWN` (no APK/XAPK acquired).
- **Sensor / Telemetry Strings (motion/gyroscope/accelerometer, battery, brightness, mute, typing/keystroke, clipboard, Wi-Fi SSID/BSSID):** `UNKNOWN` (no APK/XAPK acquired).

---

## 5. Claims Verdict Table

No binary bytes were acquired; therefore no claim can be verified or refuted from bytes.

| Source | Claim | Verdict | Evidence / Notes |
| :--- | :--- | :--- | :--- |
| `@ayoships` (7703977615165541663) | 25+ on-device AI models | `UNKNOWN` | No APK/XAPK bytes acquired (blocked on all 3 authorized sources). |
| `@ayoships` | `real_time_client_info_v2.device_info.har_predict` `{static_percent, walking_percent, lie_down_percent, by_car_percent}` | `UNKNOWN` | No APK/XAPK bytes acquired. |
| `@ayoships` | `play_time_predict` | `UNKNOWN` | No APK/XAPK bytes acquired. |
| `@ayoships` | Battery/charging/brightness/mute + 50 variables per For You batch | `UNKNOWN` | No APK/XAPK bytes acquired. |
| `@ayoships` | Unsent typed text collected (`raw_keyword` / keystroke telemetry) | `UNKNOWN` | No APK/XAPK bytes acquired. |
| `@ayoships` | Skip-prediction emergency batch (`rec_skip`) | `UNKNOWN` | No APK/XAPK bytes acquired. |
| `@ayoships` | Lost-focus live push (`lost_focus` / `live_pull`) | `UNKNOWN` | No APK/XAPK bytes acquired. |
| `@ayoships` | Dozed-off detection | `UNKNOWN` | No APK/XAPK bytes acquired. |
| `@ayoships` | Next-open prediction | `UNKNOWN` | No APK/XAPK bytes acquired. |
| `@ethanjlim` (Dec 2, 2026) | Android v47.9.3 `ActivityPrediction` with same HAR fields | `UNKNOWN` | No APK/XAPK bytes acquired. |
| `@ethanjlim` | `HandednessPrediction` | `UNKNOWN` | No APK/XAPK bytes acquired. |
| `@ethanjlim` | 52 silent engines | `UNKNOWN` | No APK/XAPK bytes acquired. |
| `@ethanjlim` | `enhance_drowsy` logic | `UNKNOWN` | No APK/XAPK bytes acquired. |

---

## 6. Verbatim Web Query Log

All queries were strictly neutral-first package/version acquisition lookups with zero answer-bearing terms:

1. `TikTok 47.9.3 com.zhiliaoapp.musically apkmirror` (domain filter: `apkmirror.com`)
2. `TikTok 47.9.3 com.zhiliaoapp.musically apkpure` (domain filter: `apkpure.com`)
3. `TikTok 47.9.3 uptodown android` (domain filter: `uptodown.com`)
4. `"com.zhiliaoapp.musically" uptodown` (domain filter: `uptodown.com`)
5. `musical-ly.en.uptodown.com versions 47.9.3` (domain filter: `uptodown.com`)

---

## 7. Unknowns List & Unblock Path

### Unknowns
- Exact APK/XAPK SHA-256, file size, split structure, and signing certificate subject/fingerprint for `com.zhiliaoapp.musically` v47.9.3.
- Presence or absence of all 17 targeted strings across `classes*.dex`, native `.so` libraries, and bundled assets.
- Actual count and taxonomy of bundled on-device ML models (`.model`/`.tflite`/`.onnx`/`.bin`/`.param` and ByteNN assets).
- Declared `AndroidManifest.xml` permissions and sensor/telemetry/typing/clipboard/Wi-Fi API call surfaces.
- Verification status of every `@ayoships` and `@ethanjlim` claim (and whether any byte-present feature is active, gated by server-side config, or feeds ranking).

### How to Unblock
A human operator can complete the Cloudflare / Turnstile gate in a standard browser on APKMirror (`https://www.apkmirror.com/apk/tiktok-pte-ltd/tik-tok-including-musical-ly/tiktok-47-9-3-release/tiktok-47-9-3-2-android-apk-download/`), APKPure (`https://apkpure.com/tiktok-app/com.zhiliaoapp.musically/download/47.9.3`), or Uptodown (`https://tiktok.en.uptodown.com/android/download/1243881481`), place the downloaded `com.zhiliaoapp.musically` v47.9.3 APK/XAPK into `/home/hatch/workspace/tiktok-har-re/`, and re-run static analysis.
