# TikTok activity prediction

Reverse-engineering findings on TikTok's on-device activity, drowsiness,
handedness, play-time, and next-open prediction systems, and the device
telemetry bundle they ride in.

![Infographic](assets/infographic.png)

## Verdict

| Claim | Verdict | Evidence |
|---|---|---|
| Lie-down detector exists | VERIFIED | `har_predict.lie_down_percent` in feed-request `device_info`; producer traced to a runtime-fetched PitayaML model (`har_service_android`) fed raw accelerometer/gyroscope data |
| 50+ variables per video batch | UNDERSTATED | Feed request is ~190 fields; `device_info` alone is 29 |
| 25+ / 52 on-device models | UNVERIFIED | 13 ship in the binary, 140+ referenced in code, runtime catalog unknown |
| Recommend scores | VERIFIED, server-side | `rec_skip/finish/like/comment/follow` returned by server, cached on device |
| Emergency batch on skip | NOT FOUND | No match in 979 MB scanned |
| Unsent typed text shapes feed | UNVERIFIED | `raw_keyword` is one string, zero references |
| Next-open prediction | VERIFIED machinery | `kairos_casper_next_open_predict`, self-grading |
| Handedness prediction | VERIFIED structure | `ohr_predict` left/right percent |
| Installed-app detection | VERIFIED structure | `app_ads_detect_rsp` versioned bitmaps in `device_info` |

## What was analyzed

| | |
|---|---|
| App | TikTok Android 47.9.3 |
| Package | `com.zhiliaoapp.musically` |
| Size | 443,404,470 bytes |
| SHA-256 | `36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48` |
| Source | Uptodown listing, hash matched |
| Method | Static only. Dex string-table and field parsing, Wire protobuf class recovery, native library inventory, YARA, entropy scan. Nothing installed or executed. |
| Coverage | 7,215,893 strings, 624 entries, 280 split APKs, 62 dex files, 598 native libraries, 979 MB |

Static analysis proves capability present in the shipped app. It does not
prove a field fires for a given user: population is controlled by
server-side experiment gates (`enable_har_predict` and family) whose
defaults are not in the binary. Server-side use of any field is
unknowable from the client. The iOS binary was not examined.

## Start here

| You want | Go to |
|---|---|
| The short version | [docs/final-verdict.md](docs/final-verdict.md) |
| Plain-language feature guides | [features/](features/) |
| What each variable means | [docs/field-definitions.md](docs/field-definitions.md) |
| Full lane reports | [reports/](reports/) |
| Raw census data | [evidence/](evidence/) |
| Reproduce it | [scripts/](scripts/) against your own copy of the APK |

## Layout

```
README.md            this file
docs/                verdict, field definitions
features/            plain-language guide per system, one README each
snippets/            recovered schemas, class chains, gate keys, inventories
reports/             per-lane analysis reports
evidence/            census JSON, string hits, identifier tables
scripts/             census and scan scripts used
assets/              infographic
```

## Provenance

Every claim traces to a byte: [PROVENANCE.md](PROVENANCE.md), one-command verifier `scripts/verify.py`, hash manifest `MANIFEST.sha256`.

## Reproduce

Get TikTok Android 47.9.3 (`com.zhiliaoapp.musically`) from a public APK
mirror and verify the SHA-256 above. The scripts in `scripts/` parse dex
string tables and field definitions directly; they never execute the app.

## Notes

Class names in the binary are obfuscated (`LX/06TX;` and similar); field
names are not. Snippets here are short recovered structures and
identifiers quoted for research and criticism. No APK, dex, native
library, or decompiled source tree is included. Not affiliated with
TikTok or ByteDance.
