# Provenance: every claim traces to a byte

## Chain of custody

1. Target: TikTok Android 47.9.3, `com.zhiliaoapp.musically`,
   443,404,470 bytes, downloaded 2026-12-17 from the Uptodown listing
   https://tiktok.en.uptodown.com/android/download/1243881481
2. SHA-256 `36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48`,
   matching the hash published on that listing. Anyone can download the
   same file and check the same hash.
3. Nothing was installed or executed. All analysis is static parsing of
   dex string tables, field definitions, and archive inventories.

## Verify it yourself in one command

```
python3 scripts/verify.py /path/to/tiktok-47-9-3.xapk
```

Stdlib only, no dependencies. It checks the XAPK hash pin, then asserts
21 headline identifiers at exact string-table indices in named dex files,
printing each dex file's own SHA-256. Recorded output:
`evidence/verify-output.txt` (ALL CHECKS PASS).

Example receipts from that run:

| Identifier | Location | String index |
|---|---|---|
| `lie_down_percent` | base `classes4.dex` (sha256 `ecd4787e...661a7`) | 54532 |
| `har_predict` | base `classes4.dex` | 51236 |
| `enable_har_predict` | base `classes4.dex` | 45438 |
| `SmartHARServiceImpl` descriptor | base `classes4.dex` | 31192 |
| `enhance_drowsy` | base `classes6.dex` (sha256 `6a6ac7ae...dd68`) | 44555 |
| `har_service_android` | base `classes5.dex` | 57617 |
| `kairos_casper_next_open_predict` | base `classes14.dex` | 58861 |
| `lost_focus` | `df_a_dex.apk!classes24.dex` | 46154 |
| `raw_keyword` | `df_a_dex.apk!classes6.dex` | 48424 |

String indices are stable for a given dex file: dex string tables are
sorted and indexed, so index 54532 in a classes4.dex with that hash is
`lie_down_percent` on any machine.

## How snippets were recovered

- Schema snippets: dex `field_id`/`class_def` parsing recovering owning
  Wire protobuf classes (scripts in `scripts/schema-lane/`), cross-checked
  by independent grep re-derivation (`evidence/rea-lane/raw/grep-rederive.txt`).
- Producer chain: class/method cross-references in
  `evidence/hydrogen/har_callers.txt` and `har_details.txt`.
- Censuses: kept scripts with raw JSON output beside each report, so every
  count can be recomputed. Counts without a kept script are labeled
  UNVERIFIED in the reports.
- Multiple independent lanes (different tools, different agents) derived
  the same class IDs and string indices; disagreements are preserved in
  `reports/secondary/SYNTHESIS.md`, not smoothed over.

## File integrity

`MANIFEST.sha256` lists the SHA-256 of every file in this repo.
Check with `sha256sum -c MANIFEST.sha256`.
