# TikTok activity prediction

Static reverse engineering of TikTok Android 47.9.3, focused on on-device
activity prediction, related behavioral models, server-controlled model
delivery, and the device telemetry included in feed requests.

![TikTok activity prediction data-flow diagram](assets/readme-hero.png)

## Key findings

| System | Finding |
|---|---|
| Activity prediction | `har_predict` contains still, walking, lying-down, and in-car percentages. |
| Activity model | Raw accelerometer and gyroscope data feed `SmartHARServiceImpl` and the runtime-delivered `har_service_android` model. |
| Drowsiness | `enhance_drowsy` tracks a likely-dozing state with confirmation hysteresis. |
| Handedness | `ohr_predict` contains left-hand and right-hand probabilities with confidence. |
| Play time | `play_time_predict` estimates viewing past 2, 8, and 12 seconds. |
| Next open | `kairos_casper_next_open_predict` predicts the next app open and records prediction accuracy. |
| Installed apps | `app_ads_detect_rsp` encodes detected and installed states as versioned bitmaps. |
| Feed request | `real_time_client_info_v2` contains a 29-field `device_info` structure within an approximately 190-field request. |
| Model delivery | 13 models ship in the app; 140+ model names are referenced; Pitaya can deliver additional models after installation. |
| User control | No user-facing toggle was found for activity prediction, next-open prediction, or idle detection. |

## Target

| Field | Value |
|---|---|
| App | TikTok |
| Platform | Android |
| Version | 47.9.3 |
| Package | `com.zhiliaoapp.musically` |
| Package size | 443,404,470 bytes |
| SHA-256 | `36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48` |
| Source | Uptodown listing; published hash matched the downloaded package |

## Scope

Analysis was static only. The package was not installed or executed.

Coverage included:

1. 280 split APKs
2. 62 dex files
3. 598 native-library entries
4. 7,215,893 extracted strings
5. 979 MB of package content

Methods included dex string-table parsing, field and class recovery, Wire
protobuf structure reconstruction, cross-reference tracing, archive and
native-library inventories, entropy scanning, and independent grep
re-derivation.

## Documentation

| Document | Contents |
|---|---|
| [features/](features/) | Plain-language guide for each system |
| [docs/field-definitions.md](docs/field-definitions.md) | Request-field definitions |
| [snippets/request-schema.md](snippets/request-schema.md) | Recovered request structure |
| [snippets/producer-chain.md](snippets/producer-chain.md) | Sensor, service, model, and request chain |
| [snippets/gates-and-delivery.md](snippets/gates-and-delivery.md) | Server gates, model inventory, and obscured containers |
| [reports/](reports/) | Per-lane analysis reports |
| [evidence/](evidence/) | Census data, string hits, and identifier tables |
| [PROVENANCE.md](PROVENANCE.md) | Chain of custody and exact identifier locations |

## Repository layout

```text
assets/
docs/
evidence/
features/
reports/
scripts/
snippets/
.gitignore
MANIFEST.sha256
PROVENANCE.md
README.md
```

## Verification

Obtain TikTok Android 47.9.3 and confirm the SHA-256 above, then run:

```bash
python3 scripts/verify.py /path/to/tiktok-47-9-3.xapk
```

The verifier uses only the Python standard library. It checks the package
hash and asserts 21 identifiers at exact dex string-table indices. Recorded
output is in [evidence/verify-output.txt](evidence/verify-output.txt).

Repository file hashes are listed in `MANIFEST.sha256`:

```bash
sha256sum -c MANIFEST.sha256
python3 scripts/secret_scan.py .
```

Credential-like manifest meta-data values are redacted in the saved evidence.

## Limitations

1. Static analysis establishes code and data structures present in the shipped app.
2. Server-side experiment gates control whether individual features run.
3. Gate defaults and per-account activation are not present in the client.
4. Server-side use and retention of submitted fields cannot be determined from the client.
5. Runtime-delivered model weights and the complete Pitaya catalog are not in the package.
6. The iOS app was not examined.

## Notes

Application class names are obfuscated; field names are not. This repository
contains short recovered structures and identifiers for research and
criticism. It does not contain the APK, dex files, native libraries, or a
decompiled source tree.

Not affiliated with TikTok or ByteDance.
