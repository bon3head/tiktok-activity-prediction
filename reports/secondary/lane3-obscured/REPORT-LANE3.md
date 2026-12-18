# Lane 3 — Obscured-info hunt (TikTok 47.9.3, lie-down investigation)

Static only. Nothing executed, installed, uploaded, decrypted, or bypassed.
Sequential RAM streaming: one split APK in memory at a time, entries streamed.

## Pin / scope / method

- Binary: `/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk`
- sha256 verified before analysis, exact match:
  `36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48`
- Census: 280 outer split APKs, 29,599 inner entries, 1,163,100,320 inner bytes.
  Per entry: extension vs first-64-bytes magic. Assets additionally: full-stream
  per-entry Shannon entropy (1 MiB chunks).
- Dex pass: string-table + type-descriptor parse (dex header offsets 0x38/0x40)
  for the 10 dex in base + `df_a_dex.apk` containing `SmartHAR`, `drowsy` (ci),
  or `IByteNNSpi`; anchor regex
  `smart_?har|drowsy|idle_?detect|bytenn|byteaidt|lie_?down|lying|/har/|harservice`
  with manual false-positive filtering (`applying/flying/underlying/bullying`).
  UTF-16LE scan: `(?:[\x20-\x7e]\x00){6,}` over raw dex, twin-checked against
  that dex's string table.
- Config pass: content search of text assets (`.json/.txt/.properties/.cfg/.ini`,
  <2 MB) for the same anchor regex.
- Scripts + raw output in this dir: `census_entropy.py` → `census.json`,
  `dex_scan.py` → `dex_scan.json` (plus `*_stdout.txt`).

## (a) Files whose extension lies

Raw extension/magic mismatches: **3,298**, of which **3,232 are 0-byte `.png`
placeholders** (e.g. `res/c/a00.png`, `res/c/a0_.png` in base APK — sequential
short names, empty bodies; resource-shrinking placeholders, not hidden payloads).
Meaningful nonzero mismatches: **66**.

### `.so` that is not ELF: 64 of 598 `.so` entries (534 are ELF)

1. **ZIP archives named `.so`: 52 entries, 95,561,932 bytes, 26 unique**
   (arm64 + armeabi-v7a duplicates), all `libdex_df_*.so`, head `504b0304`.
   Each contains exactly `classes.dex` (plus `classes2.dex` for the two big
   ones). This is the Sairam 47.7.3 pattern, confirmed present in 47.9.3 and
   apparently the standard dynamic-feature packaging, not HAR-specific:
   - `libdex_df_ship.so` 14,040,349 B → `classes.dex` 9,381,452 +
     `classes2.dex` 4,658,672; 63 anchor strings, all ByteNN-LLM
     (`ByteNNNativeTask`, `byteNNForwardType`, `BYTENN_LLM`, …) — AI classes
     do live inside a ZIP-named-`.so` here.
   - `libdex_df_camera_biz.so` 13,975,953 B → 2 dex; 10 anchor hits, all
     false positives (`applying/flying` class).
   - `libdex_df_im_bootfinish.so` 5,993,479; `libdex_df_search_biz.so`
     4,584,791; `libdex_df_pipo_bnpl.so` 2,913,175; `libdex_df_live_cast.so`
     2,153,503; `libdex_df_music_dsp.so` 1,345,751; down to
     `libdex_df_im_enterchat.so` 1,327 B (dex 1,204 B).
   - `libdex_df_pitaya.so` 247,747 B nested dex contains `ByteAIDT`;
     `libdex_df_gemini_nano.so` 492,087 B contains
     `Lcom/tiktok/android/bytenn/llm/IGeminiNanoSpi;`.
   - No nested-dex HAR/idle/drowsy anchor strings found in any of the 26.
     HAR itself is **not** in a disguised container (see §c).
2. **Custom container named `.so`: 12 entries.**
   - `\x7fKOM\x01…` head (`7f4b4f4d01000000…`): 10 entries, 5 unique × 2 arch,
     29,278,208 B total — `libmedia.so` (10,944,512 arm64 / 11,829,248 v7a),
     `liblynxsuit.so` (2,260,992), `liblynxsuit2.so` (294,912),
     `liblynxsuit3.so` (180,224), `liblynxsuit4.so` (507,904).
     Not ELF, not ZIP; contents unreadable by head-magic/static listing.
     Whether KOM is compression, encryption, or both: **UNKNOWN** (not probed
     further; no bypass tooling per lane rules).
   - `NBL1` head (`4e424c31…`): `libnterp_blacklist.so` ×2 arch, 383,484 B each.
     Name suggests an interpreter blacklist table; format **UNKNOWN**.

### Other disguised / mismatched

- `assets/nd` (base, 5,424 B): extensionless **ELF32, e_machine=3 (x86)**.
- `assets/font/TikTokSans-VF.otf` (736,760 B): TTF magic `00010000`, not OTTO.
  Benign font-format naming, most likely.
- `DebugProbesKt.bin` (1,738 B): Java class magic `cafebabe` (Kotlin coroutines
  debug probes; standard, but extension lies).
- **MicroBlink models under ringtone extension**: 11 ×
  `assets/microblink/blinkcard/Model_<sha256hex>.rtttl` in `df_ccdc_impl_ocr.apk`,
  unknown magic, entropy 7.949–7.997 (see §b). `.rtttl` is a ringtone format;
  these are opaque model blobs. Deliberate extension disguise or vendor
  convention: **UNKNOWN**.
- `assets/ep_plugin_mock.epmock` (`df_camera_biz.apk`, 2,621,440 B = exactly
  2.5 MiB, entropy 7.9999, unknown magic): highest-entropy asset in the package.
  "mock" + exact power-of-two-ish size suggests random filler; **UNKNOWN**.
- `assets/s-appsflyer/{a-,b-,c-,d-}` (6,918–11,764 B), duplicated at
  `com/appsflyer/internal/{a-,b-,c-,d-}`: heads read `java/io/Serializable`,
  `java/lang/StringBuffer` followed by high-entropy bytes — transformed/
  serialized blobs, unreadable as-is.
- `assets/builtin_network_config` (28,940 B, no extension): printable-range
  bytes that read as shifted/transformed text (head `".w#0'&<:;wodyw…"`).
  Not plaintext config; transform **UNKNOWN**, not attempted.
- `assets/na.czl` (2,094 B): unknown binary, high-byte dense.
- `assets/ph_raw` (42,967 B) + `assets/ph_index` (1,756 B): honest ZSTD magic
  (`28b52ffd`) under extensionless names; not decompressed in this lane.
- 99 × `.xrsc` (e.g. `assets/strings#lang_my/nxstring_my-MM.xrsc` 4,512,196 B):
  binary string-resource containers, unknown magic, largest asset class.
- `assets/MetadataProto_default` (1,709 B): Java-serialization magic `aced0005`
  with visible regex fragments (`[2-9]\d{9}`).
- `META-INF/services/`: 15 entries, 5 with obfuscated names
  (`ac6.b`, `tb6.a`, `tb6.g`, `wb6.b`, `yb6.b` — Pumbaa services; contents are
  plaintext FQCNs), 10 normal dotted FQCN names.
- All 62 top-level `.dex` have honest `dex\n` magic; all 569 `.json` are
  JSON-like at head; all 12 `.zip` are ZIP. No double-extension disguises
  (`.so.`/`.dex.` infix count 0).

### AI native libs (honest ELF, for cross-reference)

`libbytenn.so` 3,131,264 (config.arm64_v8a), `libbytennwrapper.so` 51,232,
`libbytennllm.so` 1,672,960 + `libbytennllm-jni.so` 149,560 +
`libclient_ai_impl_df_jni.so` 198,712 (df_ship), `libByteAIDT.so` 34,648 +
`libByteAINN.so` 51,096 (df_pitaya). All ELF; internals not examined this lane.

## (b) Asset entropy scan

762 assets, 112,560,338 B. Histogram (bits/byte): 4.5–5.0: 433 (mostly JSON),
4.0–4.5: 76, 5.0–5.5: 52, 6.0–6.5: 29, 6.5–7.0: 16, 7.0–7.5: 4,
**7.5–8.0: 60**, remainder <4.0: 92.

Flag rule ≥7.5 and ≥1 KiB → **60 assets, 10,213,321 B**:
32 PNG (legit compressed images; incl. 10 × `picking_background/pick-*.png`
7.938–7.977), 21 unknown-magic, 4 ZIP, 2 ZSTD, 1 MP4.
Entropy alone does not distinguish encryption from compression/models; the
unknown-magic subset is the obscured remainder:

- `ep_plugin_mock.epmock` 7.9999 (above) — the only ≥7.999 asset.
- `assets/s-google/google.p12` 76,476 B, 7.9977, ASN.1 head `3083012a…`
  (PKCS#12-shaped; contents not inspected).
- 11 × MicroBlink `Model_*.rtttl`, 7.949–7.997, total ≈5.4 MB.
- 4 × `s-appsflyer/{a-,b-,c-,d-}`, 7.973–7.985.
- `assets/dexopt/baseline.prof` 123,384 B, 7.9552 (`pro\0` head) +
  `baseline.profm` 5,284 B, 7.7844 — ART baseline profiles, expected format.
- `assets/model/ttfaceattrmodel/tt_face_attribute_age_v2.0.model` 158,986 B,
  7.6583; sibling `ttfacemodel/tt_face_v11.1.model` 888,558 B below flag line.
  No HAR/idle model asset found by name anywhere in the 762 assets
  (model assets are face-only by name; HAR model delivery channel **UNKNOWN**
  from assets alone — plausibly server-downloaded, not proven here).

## (c) Obfuscated class-name clusters near HAR/idle/drowsy anchors

**Negative finding: the HAR/idle/drowsy surface is essentially unobfuscated.**
Readable API, impl, log, config-key, and persistence-key strings in plain dex:

- Base `classes2.dex`: `Lcom/ss/android/ugc/aweme/ml/api/ISmartHARService;`,
  `…/SmartHARService;`, `…/ISmartIdleDetectionService;`,
  `Lcom/ss/android/ugc/aweme/ml/impl/har/SmartHARServiceImpl;`,
  `…/ml/impl/idle/SmartIdleDetectionServiceImpl;`,
  `com.tiktok.android.bytenn.llm.IByteNNSpi#com/tiktok/android/bytenn/llm/jni/ByteNNSpiImpl`.
- Base `classes4.dex`: 45 real anchor strings incl. `lie_down_percent`,
  `idle_detection_status`, `smart_har_ml`, and ~30 `HARService.*` log lines
  (`HARService.getLastOrientationResult`, `…getLastScreenStatus`,
  `…checkAndPutContinuousPredictMsg continuousPredictIntervalMs:`, …).
- Base `classes5.dex`: `har_service_android`, `client_ai_idle_detection_config`,
  `client_ai_idle_detection_track`, `libbytenn.so`.
- Base `classes6.dex`: 62 real anchor strings incl. `enhance_drowsy`,
  `enhanceDrowsyConfirmCount`, `idle_detection_phone_weekday_hour_pairs`,
  `idle_detection_suppress_backoff_seconds`,
  `idle_detection_suppress_until_timestamp`, `idle_detection_count`,
  `ml_idle_detection_strategy`, `Lcom/ss/bytenn/API;`, `ByteNNConfig`, `Tensor`.
- `df_a_dex` classes21/3/4: `SmartIdleDetectionConfig`, `LiveHarModelForDrivingHelper`,
  `TTLHSmartHARServiceReflect`, `triggerSmartHarPredict`.
- Config classes readable: `Lcom/ss/android/ugc/aweme/ml/ab/SmartHARExperiment;`
  (+`$SmartHarModel`), `…/ml/ab/SmartIdleDetectionConfig;`.

Short-name (≤2 chars) type-descriptor ratio per relevant dex — a coarse
obfuscation proxy (type table includes referenced types, not only defined
classes; caveat stands): base classes10 0.70%, 13 0.36%, 2 0.59%, 3 0.51%,
4 1.35%, 5 0.71%, 6 0.41%; df_a classes21 2.04%, 3 0.37%, 4 0.93%.
Sibling packages of HAR types show **zero** short names:
`ml/api` (12–24 types/dex), `ml/impl/har` (1 type), `ml/impl/idle` (1–2 types),
`com/ss/bytenn` (5 types). No obfuscated cluster adjacent to the anchors by
this measure. What this does **not** rule out: obfuscation inside method bodies,
renamed fields/methods within the readable classes, or string encryption for
non-anchor strings — none measured here. **UNKNOWN.**

## (d) Hidden config JSON / properties in assets

- 486 JSON assets (all JSON-like at head), 19 `.txt`, 3 `.properties` in assets
  (62 `.properties` package-wide, mostly outside assets).
- Anchor content search over all text assets <2 MB: **7 hits, 3 real** —
  `assets/dynamic_feature_install/df_ship.json` lists serviceKey
  `com.tiktok.android.bytenn.llm.IByteNNSpi`; `df_gemini_nano.json` lists
  `com.tiktok.android.bytenn.llm.IGeminiNanoSpi`. Remaining 4 are
  `applying/Outlying` false positives.
- **No HAR, idle-detection, drowsy, or lie-down config values in any asset.**
  The keys exist only as dex strings (`client_ai_idle_detection_config`,
  `smart_har_ml`, `SmartHARExperiment`), consistent with server-driven AB
  config whose values are not in the binary. That is an inference from
  absence + key naming, labeled as such; the values themselves are
  **unreadable from this binary** by this method.
- 49 `assets/dynamic_feature_install/df_*.json` manifests are plaintext and
  enumerate the dynamic features (incl. `df_preload_5/6/7.json` with no
  matching split APK in this XAPK — **UNKNOWN**, possibly server-delivered).
- `assets/df_config.json` (5,532 B), `ruler_config_ttm.json` (20,171 B),
  `builtin_network_config` (transformed, §a) exist; none matched anchors.

## (e) UTF-16LE-only strings in relevant dex

10 relevant dex scanned: **162 UTF-16LE candidates ≥6 chars, 144 not in the
string table, 0 anchor-related.** The not-in-table examples are arithmetic
progressions / punctuation runs (`'&'8'L'u'`, `()(0(6(>(E(M(R(_(n(t({(`) —
bytecode/constant-pool false positives, not hidden text. Twin-check verdict:
no evidence of UTF-16LE-hidden HAR/idle/drowsy strings. (Method limit:
printable-ASCII UTF-16LE only; non-ASCII or XOR'd UTF-16 would not match.)

## What remains unreadable (unsmoothed)

1. `\x7fKOM` containers: 29.3 MB across `libmedia.so` + `liblynxsuit*.so` —
   format, compression vs encryption, and contents all UNKNOWN.
2. `libnterp_blacklist.so` `NBL1` format UNKNOWN.
3. 11 MicroBlink `Model_*.rtttl` blobs + 2 face `.model` files: opaque,
   near-maximal entropy; architecture/weights unreadable statically here.
4. `ep_plugin_mock.epmock` 2.5 MiB at entropy 7.9999: purpose UNKNOWN.
5. `builtin_network_config`, `na.czl`, `s-appsflyer/*-`: transformed blobs,
   transform UNKNOWN, not attempted.
6. 99 `.xrsc` binary string resources; `ph_raw/ph_index` ZSTD (not decompressed
   this lane); `google.p12`; `baseline.prof/profm` internals.
7. HAR/idle/drowsy **config values and thresholds** (incl. what
   `enhance_drowsy_confirm_count` defaults to, suppression/backoff values,
   `lie_down_percent` semantics): keys readable, values absent from assets —
   server-side or compiled-in constants not extracted here. UNKNOWN.
8. HAR model file: no named model asset in the package; delivery/storage
   channel UNKNOWN from this lane.
9. Native ELF internals (`libbytenn.so` etc.), method-body-level obfuscation,
   field/method renaming inside readable classes, appended/embedded payloads
   beyond head magic, binary XML/`resources.arsc` contents, and the 52 dex
   outside the relevant-10 set: not examined. UNKNOWN, not negative.
10. Entropy flags cannot separate encryption from compression/model weights;
    every "encrypted-looking" label above is entropy + unknown magic only.
