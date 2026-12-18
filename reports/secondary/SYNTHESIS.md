# Secondary swarm synthesis: TikTok lie-down / on-device AI

Date: 2026-12-17. Coordinator synthesis of 4 lanes. Binary lanes pinned TikTok Android 47.9.3 XAPK sha256 36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48, static only. Primary swarm lanes not read except prior-art.

Lane reports:
1. lane1-transcribe/REPORT-LANE1.md — Ethan reels transcribed final grade; Ayo reused.
2. lane2-sources/REPORT-LANE2.md — Sairam x4 + xander.bot, 359-row identifier table.
3. lane3-obscured/REPORT-LANE3.md — disguised files, entropy, obfuscation hunt in 47.9.3.
4. lane4-taxonomy/REPORT-LANE4.md — manifest/dex sensor inventory + model taxonomy.

## Headline verdicts

1. Lie-down detector: VERIFIED in 47.9.3 bytes. `lie_down_percent`, `walking_percent`, `static_percent`, `by_car_percent` in base classes4 dex (lane 4), `SmartHARServiceImpl` and `enhance_drowsy_confirm_count` readable plain dex (lane 3). HAR surface is NOT obfuscated.
2. Obscured layer is elsewhere: 52 ZIP archives named `libdex_df_*.so` (26 unique, 95.6 MB, each a classes.dex; `libdex_df_ship.so` 14.0 MB ByteNN-LLM classes), 10 `\x7fKOM` custom containers (29.3 MB, unreadable), 2 `NBL1`, 11 MicroBlink models under `.rtttl` ringtone extension, transformed config blobs. No HAR in nested dex. Census: 280 split APKs, 29,599 inner entries, 66 meaningful extension/magic mismatches.
3. HAR thresholds/config are NOT in the binary: 486 JSON assets searched, no HAR/idle thresholds; keys `client_ai_idle_detection_config`, `smart_har_ml` imply server AB config (inference labeled). No HAR model asset by name; delivery channel unknown.
4. Reporter audio is thin: only 3 name-like identifiers spoken across Ayo + both Ethan reels ("recommend scores", "predicted age group", "enhanced drowsy"). `ActivityPrediction`, `HandednessPrediction`, `TypingTracker`, `SmartIdleDetectionServiceImpl`, SSID/BSSID, pause-autoplay: none spoken; those came from captions/overlays/summaries. Ethan reels are near-duplicate cuts of one script.
5. Byte-verified in 47.9.3 (lane 4, 44 dex): HAR percent + attitude fields, `enhance_drowsy` + confirm counter, playtime service, kairos next-open task + `ml_kairos_*` accuracy telemetry, `predicted_age_group` + `gender_probability`, `rec_skip/finish/like/comment/follow` client fields, battery/brightness/mute/headset field strings, Wi-Fi `getScanResults`/`BSSID`/`getSSIDs` strings.
6. NOT found in 44 dex, UNVERIFIED for this build: `thumb_zone`/`HandednessPrediction`, `TypingTracker`/`typed_text` (only `raw_keyword` x1), `drowsy_state`, `tilt_pitch/roll`, `cold_start_prob`, `rec_staytime`, `ohr_cluster`, `ActivityPrediction`. Negatives bounded: split manifests, native, server-pushed payloads unscanned.

## Merged identifier picture

Full tables: lane2 (359 rows, sources S1-S5) and lane1 (61 claims rows). Key models/tasks:
- 47.7.3 (Sairam): `enhance_drowsy`, `har_predict` codes 0 static/1 walking/2 by car/3 lying/4 by subway, `playtime_ml` lt/gt, `live_android_inner_xgb` 0.78, `OhrAndroidModel_v1`, `intelligence_push_ctr_xgb`, `client_ai_download`.
- 48.1.4 (xander.bot Pitaya): `vod_playtime_prediction_v2_3.0`, `hh_backtrack_predict`, `kairos_casper_next_open_predict_2.0`, `permission_trigger`, `tiktok_fyp_rerank_group`, `exit_reason`, `tt_real_time_feature`, `dynamic_performance_score`, `innerpush_universal_trigger`.
- Thresholds: accel+gyro SENSOR_DELAY_GAME ~50 Hz or UI ~15 Hz, ring buffers 64-128, walking band 1.5-2.5 Hz; bed posture lying OR tilt topDown=5 AND leftRight=8; idle threshold value unrecovered; confirm >=2 cycles; skip momentum window 10; prefetch lt 100 KiB/1, gt ~2 MiB/3, battery <15% floor, drowsy halt; kairos label sample rate 1 vs tracking 0.05.

## Sensor table (summary, lane 4)

- VERIFIED, permission-free: accelerometer, gyroscope, battery, brightness, volume/mute, headset, touch, IME. No HIGH_SAMPLING_RATE_SENSORS.
- Declared unexpected: DETECT_SCREEN_CAPTURE/RECORDING, ACCESS_LOCAL_NETWORK, NFC, MANAGE_OWN_CALLS, USE_BIOMETRIC/FINGERPRINT, SYSTEM_ALERT_WINDOW, ACCESS_MEDIA_LOCATION, Bluetooth scan/advertise/connect, ad-identity, AICore bind, android.hardware.npu feature.
- Ruled out: step counter, heart rate (no ACTIVITY_RECOGNITION/BODY_SENSORS, zero strings); proximity/pressure zero evidence; magnetometer only 3 probe strings. Location fine+coarse, no background.
- Caveat: Sensor.TYPE_* inlined ints invisible to string scan; runtime registration/rates/gates unknown.

## Model taxonomy (summary, lane 4)

9 rows: 7 on-device + rec_* server family + Pitaya framework (ByteNN is runtime, not a model). HAR predicts posture/activity from accel+gyro, outputs percent fields toward feed context; enhance_drowsy predicts sleep from HAR+idle, confirmed state pauses prefetch/pre-warm (Sairam), autoplay pause unproven; playtime predicts watch time, scales prefetch; kairos predicts next open, labels uploaded rate 1, consumer untraced; face classifier outputs age group + gender probability, destination unknown; handedness/thumb_zone and TypingTracker unverified in 47.9.3 bytes.

## Claims graded

VERIFIED (47.9.3 bytes): HAR percent fields, enhance_drowsy machinery, kairos task, predicted_age_group/gender_probability, rec_* client fields, disguised dex archives, permission-free accel/gyro surface.
CORROBORATED (independent sources): drowsy pauses prefetch, next-open labels uploaded, model-count magnitude (tens of tasks), rec scores as server outputs, early batch pull.
UNVERIFIED: exact model count (25+/31/52 all unstated rules), unsent-text collection/feed use, Wi-Fi upload (strings yes, upload no), handedness, TypingTracker, server ranking use of har/drowsy context, iOS parity, background-start purpose.
DISAGREEMENT (preserved): pull_type 4 = emergency (Sairam) vs launch/refresh (xander); feed endpoint GET /aweme/v1/feed/ vs POST /aweme/v2/feed/; OhrAndroidModel vs kairos as next-open; Ethan 52 vs Ayo 25+; Ethan 57 inputs vs Ayo 50+ variables; sleep mechanism naming differs per reporter.

## Unknowns, unsmoothed

KOM/NBL1 container contents (compression vs encryption unknown); .rtttl/.model weights; ep_plugin_mock.epmock (2.5 MiB, entropy 7.9999); transformed config blobs; HAR config values, thresholds, model delivery; native ELF internals; method-body obfuscation; appended payloads beyond head magic; split-manifest permissions; server-pushed payload contents; runtime gates/sample rates for regular logged-in user; server use of context; age/gender destination; SSID/BSSID upload vs local use; playtime/kairos input sets; Pitaya census for 47.9.3; on-screen text in Ethan reels not OCR-checked.
