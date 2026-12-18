# Lane 2 — Source-text extraction: TikTok lie-down / on-device AI identifiers

Date: 2026-12-17 (EST). Method: `browser.open` on each URL verbatim; all five pages loaded fully, no failures, no search-cache fallback needed. Exact spellings preserved, including truncations and casing. Rows grouping slash-separated names contain multiple identifiers; counts below are table rows.

## Sources

1. **S1** — https://sairamkotha.hashnode.dev/from-sensor-events-to-a-bedtime-detector-inside-tiktok-s-enhance-drowsy-code — "Inside TikTok's enhance_drowsy Sensor State Machine", Part 3. Static analysis, TikTok Android **47.7.3**. Published 2026-11-19.
2. **S2** — https://sairamkotha.hashnode.dev/7-on-device-ai-patterns-worth-copying-from-reading-tiktok-s-android-app — "7 On-Device AI Patterns", checklist summary of same series. **47.7.3**. Published 2026-11-28.
3. **S3** — https://sairamkotha.hashnode.dev/how-tiktok-s-android-client-turns-a-prediction-into-a-buffering-decision — Part 2, buffering loop. **47.7.3**. Published 2026-11-19.
4. **S4** — https://medium.com/@sairamkotha/the-ai-code-in-tiktoks-android-app-hides-in-files-named-so-d2636c91bac6 — Part 1, .so/ZIP packaging. **47.7.3** (`com.zhiliaoapp.musically`). Nov 19, 2026.
5. **S5** — https://www.xander.bot/writeups/tiktok-android-48-1-4-feed-algorithm — TikTok Android **48.1.4**, versionCode 2024801040, rooted Android 14 x86_64 emulator, logged out, mitmproxy + Pitaya task unpacking. Captures 2026-12-08/09. Independent author/method from S1–S4.

S1–S4 are one author (Sai Ram Kotha), one APK, static only, no runtime captures. S5 is runtime + server-pushed Pitaya tasks, logged-out only. Cross-source agreement between S1–S4 is therefore not independent corroboration.

## Counts (359 table rows)

By type: field/variable/param 130; threshold/rate/numeric 67; model/task/feature 43; file/endpoint 39; class/interface 33; method/function 15; enum/label/tag 10; author-example (NOT TikTok) 9; sensor/constant 7; package 6.
By source: S1 79; S2 15; S3 62; S4 35; S5 168.

## Lie-down core (the load-bearing subset)

- Sensors: accelerometer + gyroscope via `SmartHARService` (`com.ss.android.ugc.aweme.ml.impl.har`, adapters `12d1`/`12d2`/`12cz`), `SENSOR_DELAY_GAME` or `SENSOR_DELAY_UI` (~50 Hz / ~15 Hz nominal Android hints), ring buffers 64–128 samples, features = magnitude, 1.5–2.5 Hz spectral energy, low-pass gravity stored as `cur_har_last_top_down_att` / `cur_har_last_left_right_att`.
- Classifier `har_predict`: 0 static, 1 walking, 2 by car, 3 lying, 4 by subway.
- Bedtime check (`SmartIdleDetectionServiceImpl` + `0Mrk`): bed posture = (`motionMode==3`) OR (`topDownTilt==5` AND `leftRightTilt==8`), plus touch idle > `DROWSY_CANDIDATE_MS` (value unrecovered). States `drowsy_state` 0 awake / 1 candidate / 2 confirmed; confirmation needs `confirmCounter>=2` (second evaluation cycle).
- Confirmed effects (client, observed in code): `SmartFeedPreloadServiceImpl.pausePrefetchQueue()`, `SmartVideoPrerender.disableHardwareDecoding()`, prefetch halted. `har_status`, `drowsy_state`, `tilt_pitch`, `tilt_roll`, `idle_ms` ride on feed requests. Server use is inference in S1/S3, not observed.
- S5 (48.1.4, logged out) contains **no** HAR/drowsy/lying identifiers at all: no `har_status`, `drowsy_state`, tilt, or sensor task in its ~70 Pitaya tasks or captured request context (field 144). That is absence in a logged-out emulator capture, not proof of removal.

## Top model/task names

47.7.3 static (S1/S3/S4): `enhance_drowsy`, `har_predict`, `playtime_ml` (labels `lt`/`gt`), `live_android_inner_xgb` (threshold 0.78), `OhrAndroidModel_v1`, `intelligence_push_ctr_xgb`, `client_ai_download`, runtimes ByteNN/ByteDT (`libbytenn.so`, `libbytennllm.so`, `libByteAIDT.so`).
48.1.4 Pitaya (S5): `vod_playtime_prediction` (`vod_playtime_prediction_v2_3.0`), `hh_backtrack_predict` (`hh_backtrace_predict_1.0`, 140 trees, threshold 0.8), `kairos_casper_next_open_predict` (`..._2.0`), `permission_trigger`, `intelligence_push` (`intelligence_push_ctr_xgb_20240823_1.0`), `tiktok_fyp_rerank_group` → `tiktok_showtime_live_gap`/`tiktok_showtime_ad_gap` (no model; only feed-order task), `exit_reason`, `tt_real_time_feature`, `client_feature_upload_pty`, `dynamic_performance_score`, `quick_share_button`, `repost_guides`, `innerpush_universal_trigger`.

## Thresholds / sample rates (headline)

- Sampling: ~50 Hz (`SENSOR_DELAY_GAME`, ~20 ms) or ~15 Hz (`SENSOR_DELAY_UI`, ~60 ms); >200 Hz needs `HIGH_SAMPLING_RATE_SENSORS`. Buffers 64–128; walking band 1.5–2.5 Hz.
- Drowsy: tilt codes 5+8, idle > `DROWSY_CANDIDATE_MS` UNKNOWN, confirm ≥2 cycles.
- Skip momentum: window 10, 2 consecutive `watch_ratio<0.15` + swipe >3.0 px/ms + `cached_item_count<=3` → `pull_type=4`. Prefetch: `lt` 100 KiB/1 ahead; `gt` up to ~2 MiB/3 ahead; battery <15% 100 KiB/1; drowsy confirmed halt.
- Gates (S2): translation ≥8% visible + 100 ms dwell; Creator Studio 224×224, ≤50 frames, 128-dim/512-byte embedding.
- S5: hh threshold 0.8, +2000 ms trigger, 531 features; vod 108 inputs; kairos label sample rate 1 vs `tracking_sample_rate` 0.05, retention 42 d, horizon 24 h; exit_reason poll 300000 ms, half-life 604800000 ms; rerank t0=1/t1=30 s, ad-drop 600 s; permission exit window 86400 s, feature-upload rate 1; intelligence_push label window 7200 s; quick_share ≤7/day.

## Disagreements / inconsistencies / unknowns

1. **`pull_type` mapping conflicts.** S3 (47.7.3): 1 initial, 2 pull-to-refresh, 3 load more, 4 emergency recovery. S5 (48.1.4 observed): 8=load-more, 0/4=launch/refresh. Either version change or S3's mapping is wrong; do not merge. S3's `pull_type=4` emergency claim is directly contradicted by S5's 4=launch/refresh observation.
2. **Feed endpoint differs.** S3: `GET /aweme/v1/feed/`. S5: `POST /aweme/v2/feed/` (protobuf, `tiktok.feed.fyp_api`). Version/method difference, unresolved.
3. **Next-open model naming.** S1: `OhrAndroidModel_v1` / `SmartOHRServiceImpl` / `ohr_cluster`, 15-min window, 100 KiB×2 prefetch. S5: `kairos_casper_next_open_predict_2.0`, `prediction_minutes`/`cold_start_prob`/`BTP_FEED`, consumer untraced. Possibly same system renamed (OHR→Kairos/Casper) or parallel systems; neither source links them. S1's prefetch chain is asserted; S5 explicitly does not trace the consumer.
4. **Push model naming.** S1 `intelligence_push_ctr_xgb` vs S5 task `intelligence_push` + model `intelligence_push_ctr_xgb_20240823_1.0` — consistent stem, S5 adds date/version. Strongest cross-source match.
5. **`hh_backtrack_predict` vs `hh_backtrace_predict_1.0`** (S5 internal): task/desc say backtrack, model file says backtrace. Preserved as-is; likely ByteDance's own inconsistency.
6. **Kairos input count.** S5: 38 standardised config inputs, but label event carries 48 inputs + `minutes_to_next_target_event`. Unexplained in source.
7. **1B-param weight size.** S2 ~560 MB vs S4 ~563 MB (~537 MiB). Rounding only.
8. **`libbytennllm.so` size.** S4 1.45 MiB and 1,525,504 bytes (~1.455 MiB); S2 ~1.455 MiB. Consistent.
9. **Unknowns stated by sources:** tilt-code angle ranges; `DROWSY_CANDIDATE_MS` value; server use of `har_status`/`drowsy_state`/`pull_type`; `playtime_ml` weights; which weights `client_ai_download` serves to which devices; motive for DEX-as-.so packaging; queue-number meanings in S5 (queue 2 = video-consumption is speculation); hh_backtrack consumer; kairos consumer; exit_reason/kairos server consumption; codec-selection-by-battery (S3: least verified, lead only); `smart_live_preview_p…` truncated class name (S1); `permission_trigger_auto_update_20260513_…` truncated model name (S5).
10. **Reconstructed vs verbatim.** S1/S3/S4 code snippets are explicitly reconstructed; locals like `motionMode`, `bedPosture`, `harBuffer`, `client_ai_predictions` may be author's names, not decompiled names. Author-example identifiers are typed separately in the table and must not be cited as TikTok code. S3's request-body JSON is an illustration, not a capture; its 20 query keys are a partial list with illustrative values. S5 values are captured traffic (logged-out emulator) unless marked guess/speculation in source.
11. **Coverage gap.** S5 never sees HAR/drowsy (see above); S1–S4 never mention Pitaya, `get_task`, minpy, or any S5 task except push/OHR stems. The two investigations describe largely disjoint layers (bundled DEX-in-.so ML vs server-pushed Pitaya tasks) on different versions.

## Master identifier table

| identifier | type | meaning per source | source | version analyzed |
|---|---|---|---|---|
| `SmartHARService` | class/interface | HAR sensor service; registers accel+gyro listener | S1 | 47.7.3 |
| `12d1` | class/interface | obfuscated SmartHARService adapter class | S1 | 47.7.3 |
| `12d2` | class/interface | obfuscated SmartHARService adapter class | S1 | 47.7.3 |
| `12cz` | class/interface | obfuscated SmartHARService adapter class | S1 | 47.7.3 |
| `12ac` | class/interface | evidence file class; role not stated in article body | S1 | 47.7.3 |
| `SmartIdleDetectionServiceImpl` | class/interface | combines activity state + touch inactivity for bedtime check | S1 | 47.7.3 |
| `0Mrk` | class/interface | obfuscated helper for idle/drowsy check | S1 | 47.7.3 |
| `SmartFeedPreloadServiceImpl` | class/interface | pausePrefetchQueue() called on drowsy confirmed | S1 | 47.7.3 |
| `SmartVideoPrerender` | class/interface | disableHardwareDecoding() called on confirmed (decoder pre-warm off) | S1 | 47.7.3 |
| `SmartOHRServiceImpl` | class/interface | offline habit forecasting service | S1 | 47.7.3 |
| `SmartOHRExperiment_SmartOhrModel` | class/interface | evidence file; OHR experiment/model class (exact mixed casing) | S1 | 47.7.3 |
| `SensorManager` | class/interface | Android sensor registration (platform, reconstructed code) | S1 | 47.7.3 |
| `WorkManager` | class/interface | Android job scheduler; wakes network engine in OHR chain (platform) | S1 | 47.7.3 |
| `com.ss.android.ugc.aweme.ml.impl.har` | package | package of SmartHARService | S1 | 47.7.3 |
| `enhance_drowsy` | model/task/feature | named feature/code area: sensor bedtime detector (title/short answer) | S1 | 47.7.3 |
| `har_predict` | model/task/feature | activity classifier; outputs codes 0-4 | S1 | 47.7.3 |
| `live_android_inner_xgb` | model/task/feature | XGBoost-style churn scorer evaluated if fast-skipping continues | S1 | 47.7.3 |
| `tt_liveinfo_page_preload` | model/task/feature | Live metadata preload triggered when churn scorer trips | S1 | 47.7.3 |
| `smart_live_preview_p…` | model/task/feature | TRUNCATED in extracted source; starts connection to active Live room | S1 | 47.7.3 |
| `OhrAndroidModel_v1` | model/task/feature | next-open habit forecast model (SmartOHRServiceImpl) | S1 | 47.7.3 |
| `intelligence_push_ctr_xgb` | model/task/feature | push-timing model informed by OHR chain | S1 | 47.7.3 |
| `harBuffer` | field/variable/param | ring buffer receiving (x,y,z,timestamp) listener samples (reconstructed name) | S1 | 47.7.3 |
| `cur_har_last_top_down_att` | field/variable/param | stored low-pass gravity top-down attitude code | S1 | 47.7.3 |
| `cur_har_last_left_right_att` | field/variable/param | stored low-pass gravity left-right attitude code | S1 | 47.7.3 |
| `har_status` | field/variable/param | activity state sent with feed request | S1 | 47.7.3 |
| `drowsy_state` | field/variable/param | drowsy state sent with feed request | S1 | 47.7.3 |
| `motionMode` | field/variable/param | reconstructed local: getLastHarStatus(); 3=lying | S1 | 47.7.3 |
| `topDownTilt` | field/variable/param | reconstructed local: getTopDownAttribute() integer code | S1 | 47.7.3 |
| `leftRightTilt` | field/variable/param | reconstructed local: getLeftRightAttribute() integer code | S1 | 47.7.3 |
| `idleMs` | field/variable/param | reconstructed local: elapsedRealtime - last touch-down | S1 | 47.7.3 |
| `bedPosture` | field/variable/param | reconstructed local: (motionMode==3) OR (topDownTilt==5 AND leftRightTilt==8) | S1 | 47.7.3 |
| `candidate` | field/variable/param | reconstructed local set =1 on candidate | S1 | 47.7.3 |
| `confirmed` | field/variable/param | reconstructed local set =2 on confirmed | S1 | 47.7.3 |
| `confirmCounter` | field/variable/param | reconstructed counter; >=2 confirms | S1 | 47.7.3 |
| `touchTracker` | field/variable/param | reconstructed touch tracker object | S1 | 47.7.3 |
| `harService` | field/variable/param | reconstructed HAR service reference | S1 | 47.7.3 |
| `listener` | field/variable/param | reconstructed SensorManager listener | S1 | 47.7.3 |
| `sm / accel / gyro / context` | field/variable/param | reconstructed locals in sampling snippet | S1 | 47.7.3 |
| `getLastHarStatus()` | method/function | returns HAR activity code | S1 | 47.7.3 |
| `getTopDownAttribute()` | method/function | returns top-down tilt integer code | S1 | 47.7.3 |
| `getLeftRightAttribute()` | method/function | returns left-right tilt integer code | S1 | 47.7.3 |
| `getLastTouchDownTimestamp()` | method/function | last touch-down time for idle calc | S1 | 47.7.3 |
| `pausePrefetchQueue()` | method/function | SmartFeedPreloadServiceImpl; on drowsy confirmed | S1 | 47.7.3 |
| `disableHardwareDecoding()` | method/function | SmartVideoPrerender; on drowsy confirmed | S1 | 47.7.3 |
| `registerListener()` | method/function | SensorManager registration (platform/reconstructed) | S1 | 47.7.3 |
| `getDefaultSensor()` | method/function | SensorManager sensor lookup (platform/reconstructed) | S1 | 47.7.3 |
| `elapsedRealtime()` | method/function | SystemClock monotonic clock (platform/reconstructed) | S1 | 47.7.3 |
| `TYPE_ACCELEROMETER` | sensor/constant | accelerometer sensor type | S1 | 47.7.3 |
| `TYPE_GYROSCOPE` | sensor/constant | gyroscope sensor type | S1 | 47.7.3 |
| `SENSOR_DELAY_GAME` | sensor/constant | requested sampling delay (or SENSOR_DELAY_UI) | S1 | 47.7.3 |
| `SENSOR_DELAY_UI` | sensor/constant | alternative requested sampling delay | S1 | 47.7.3 |
| `HIGH_SAMPLING_RATE_SENSORS` | sensor/constant | Android 12+ permission required only >200 Hz (platform) | S1 | 47.7.3 |
| `SENSOR_SERVICE` | sensor/constant | Context service name (platform/reconstructed) | S1 | 47.7.3 |
| `DROWSY_CANDIDATE_MS` | sensor/constant | idle threshold constant; VALUE NOT RECOVERED | S1 | 47.7.3 |
| `~20 ms / ~50 Hz` | threshold/rate/numeric | nominal SENSOR_DELAY_GAME period/rate (Android hint, not TikTok-measured) | S1 | 47.7.3 |
| `~60 ms / ~15 Hz` | threshold/rate/numeric | nominal SENSOR_DELAY_UI period/rate (Android hint) | S1 | 47.7.3 |
| `>200 Hz` | threshold/rate/numeric | HIGH_SAMPLING_RATE_SENSORS permission boundary (Android 12+) | S1 | 47.7.3 |
| `64-128 samples` | threshold/rate/numeric | ring buffer size; ~1.3-2.6 s at 50 Hz | S1 | 47.7.3 |
| `1.5-2.5 Hz band` | threshold/rate/numeric | spectral-energy feature band (walking cadence) | S1 | 47.7.3 |
| `har code 0=static,1=walking,2=by car,3=lying,4=by subway` | threshold/rate/numeric | har_predict output codes | S1 | 47.7.3 |
| `tilt codes topDown=5 AND leftRight=8` | threshold/rate/numeric | alternative bed-posture route; angle ranges UNKNOWN, not degrees | S1 | 47.7.3 |
| `confirmCounter >= 2` | threshold/rate/numeric | second evaluation cycle required to confirm | S1 | 47.7.3 |
| `drowsy 0=awake,1=candidate,2=confirmed` | threshold/rate/numeric | three-state machine states | S1 | 47.7.3 |
| `0.78` | threshold/rate/numeric | live_android_inner_xgb score threshold as reported by cited source | S1 | 47.7.3 |
| `15-minute window` | threshold/rate/numeric | OHR: probability rise inside window triggers prefetch chain | S1 | 47.7.3 |
| `first 100 KiB chunks of two videos` | threshold/rate/numeric | OHR-triggered prefetch into disk cache | S1 | 47.7.3 |
| `rolling 7-day session-frequency vector` | threshold/rate/numeric | OhrAndroidModel_v1 input | S1 | 47.7.3 |
| `hour of day / day of week / time since last close / notification interaction history` | threshold/rate/numeric | OhrAndroidModel_v1 inputs (unnamed fields) | S1 | 47.7.3 |
| `12d1.java / 12d2.java / 12cz.java` | file/endpoint | evidence: SmartHARService adapters | S1 | 47.7.3 |
| `0Mrk.java` | file/endpoint | evidence: obfuscated idle helper | S1 | 47.7.3 |
| `SmartIdleDetectionServiceImpl.java` | file/endpoint | evidence file | S1 | 47.7.3 |
| `12ac.java` | file/endpoint | evidence file | S1 | 47.7.3 |
| `SmartOHRServiceImpl.java` | file/endpoint | evidence file | S1 | 47.7.3 |
| `SmartOHRExperiment_SmartOhrModel.java` | file/endpoint | evidence file | S1 | 47.7.3 |
| `magnitude(x,y,z)` | author-example (NOT TikTok) | author minimal example function | S1 | 47.7.3 |
| `Gravity / alpha=0.9f / gx,gy,gz / update() / pitchDeg() / rollDeg()` | author-example (NOT TikTok) | author low-pass gravity example | S1 | 47.7.3 |
| `Drowsy {AWAKE,CANDIDATE,CONFIRMED}` | author-example (NOT TikTok) | author enum example | S1 | 47.7.3 |
| `DrowsyMachine / confirmAfter=2 / hits / evaluate(bedPosture,idleLongEnough)` | author-example (NOT TikTok) | author debounce example | S1 | 47.7.3 |
| `'pillow tilt'` | author-example (NOT TikTok) | author's own label, explicitly not in code | S1 | 47.7.3 |
| `Google AICore` | class/interface | platform translation model route when available (platform) | S2 | 47.7.3 |
| `ByteNN (runtime)` | class/interface | bundled fallback runtime if AICore absent/throws | S2 | 47.7.3 |
| `Creator Studio vision code` | class/interface | samples keyframes, 224x224, embedding on upload (unnamed classes) | S2 | 47.7.3 |
| `QK4_0` | model/task/feature | 4-bit block quantization format supported by runtime | S2 | 47.7.3 |
| `>=8% of own area visible` | threshold/rate/numeric | translation view-visibility gate | S2 | 47.7.3 |
| `100 ms dwell` | threshold/rate/numeric | translation dwell gate; scroll away earlier drops job | S2 | 47.7.3 |
| `224×224` | threshold/rate/numeric | Creator Studio keyframe resize | S2 | 47.7.3 |
| `50 frames cap` | threshold/rate/numeric | Creator Studio vision run cap | S2 | 47.7.3 |
| `128-dimension, 512-byte embedding` | threshold/rate/numeric | attached to Creator Studio upload | S2 | 47.7.3 |
| `50 Hz listener` | threshold/rate/numeric | motion sampling cost cited (matches S1 SENSOR_DELAY_GAME) | S2 | 47.7.3 |
| `awake/candidate/confirmed + second cycle` | threshold/rate/numeric | drowsy states restated | S2 | 47.7.3 |
| `32 weights = 18 bytes = 4.5 bits/weight` | threshold/rate/numeric | QK4_0 arithmetic | S2 | 47.7.3 |
| `~560 MB weights for 1B params` | threshold/rate/numeric | author arithmetic, not a shipped-model claim | S2 | 47.7.3 |
| `298 .so files (arm64): 270 ELF, 23 ZIP-of-DEX, 5 neither` | threshold/rate/numeric | APK format audit counts | S2 | 47.7.3 |
| `libbytennllm.so (~1.455 MiB)` | file/endpoint | LLM inference runtime, not weights | S2 | 47.7.3 |
| `SmartFeedPreloadServiceImpl` | class/interface | feed preload service | S3 | 47.7.3 |
| `SmartFeedLoadMoreServiceImpl` | class/interface | early batch / load-more service | S3 | 47.7.3 |
| `SmartPlaytimePredictServiceImpl` | class/interface | skip-momentum / playtime prediction; sliding window 10 | S3 | 47.7.3 |
| `SmartHARService` | class/interface | source of har_status (adapters cited) | S3 | 47.7.3 |
| `SmartOHRServiceImpl` | class/interface | cited in evidence list | S3 | 47.7.3 |
| `BatteryManager` | class/interface | source of battery_pct/battery_status (platform) | S3 | 47.7.3 |
| `PlayerController-fallback` | class/interface | evidence file stem; codec/player fallback lead | S3 | 47.7.3 |
| `playtime_ml` | model/task/feature | playtime predictor; returns lt/gt labels | S3 | 47.7.3 |
| `lt` | model/task/feature | label: short expected dwell, under ~2 s | S3 | 47.7.3 |
| `gt` | model/task/feature | label: long expected dwell | S3 | 47.7.3 |
| `feed_load_more_ml` | model/task/feature | req_from / request_trigger value: ML-scheduled request | S3 | 47.7.3 |
| `p_skip` | field/variable/param | server score: swipe away within roughly 2 s | S3 | 47.7.3 |
| `p_finish / p_like / p_comment / p_share` | field/variable/param | server pre-computed candidate scores | S3 | 47.7.3 |
| `har_status` | field/variable/param | query param: e.g. walking, lying (string example) | S3 | 47.7.3 |
| `tilt_pitch / tilt_roll` | field/variable/param | query params: integer codes from cur_har_last_*_att | S3 | 47.7.3 |
| `cur_har_last_top_down_att / cur_har_last_left_right_att` | field/variable/param | source fields for tilt_pitch/tilt_roll | S3 | 47.7.3 |
| `screen_orientation` | field/variable/param | 0 portrait, 1 landscape | S3 | 47.7.3 |
| `battery_pct / battery_status` | field/variable/param | device state params | S3 | 47.7.3 |
| `screen_brightness` | field/variable/param | 0.0 to 1.0 | S3 | 47.7.3 |
| `volume_level / is_mute / is_headset` | field/variable/param | audio level and routing | S3 | 47.7.3 |
| `device_type` | field/variable/param | hardware model string | S3 | 47.7.3 |
| `idle_ms` | field/variable/param | time since last touch-down | S3 | 47.7.3 |
| `drowsy_state` | field/variable/param | 0 awake, 1 candidate, 2 confirmed | S3 | 47.7.3 |
| `thumb_zone` | field/variable/param | predicted left/right hand | S3 | 47.7.3 |
| `ohr_cluster` | field/variable/param | habit-cluster ID | S3 | 47.7.3 |
| `ac / network_type` | field/variable/param | Wi-Fi or cellular generation | S3 | 47.7.3 |
| `mcc_mnc` | field/variable/param | carrier identifiers | S3 | 47.7.3 |
| `loadmore_latency` | field/variable/param | moving median of recent feed-call latency | S3 | 47.7.3 |
| `cached_item_count` | field/variable/param | unwatched videos left in local queue | S3 | 47.7.3 |
| `pull_type` | field/variable/param | 1 initial, 2 pull-to-refresh, 3 load more, 4 emergency recovery | S3 | 47.7.3 |
| `req_from` | field/variable/param | provenance, e.g. feed_load_more_ml | S3 | 47.7.3 |
| `request_trigger` | field/variable/param | reconstructed body field (=feed_load_more_ml in illustration) | S3 | 47.7.3 |
| `client_ai_predictions` | field/variable/param | reconstructed body object (illustration, not capture) | S3 | 47.7.3 |
| `playtime_ml_label` | field/variable/param | reconstructed body field, e.g. lt | S3 | 47.7.3 |
| `har_activity_label` | field/variable/param | reconstructed body field, e.g. lying | S3 | 47.7.3 |
| `drowsy_state_level` | field/variable/param | reconstructed body field, e.g. 1 | S3 | 47.7.3 |
| `playback_sequence` | field/variable/param | reconstructed recent-video history array | S3 | 47.7.3 |
| `watch_ratio` | field/variable/param | watched fraction; also body history field | S3 | 47.7.3 |
| `is_finish` | field/variable/param | body history field, e.g. 0 | S3 | 47.7.3 |
| `exit_method` | field/variable/param | body history field, e.g. swipe_up | S3 | 47.7.3 |
| `swipe_up` | field/variable/param | exit_method example value | S3 | 47.7.3 |
| `watched milliseconds / swipe exit / audio state` | field/variable/param | unnamed body history items | S3 | 47.7.3 |
| `partial list of 20 keys` | threshold/rate/numeric | recovered query-param keys, explicitly not full set | S3 | 47.7.3 |
| `sliding window of 10 recent items` | threshold/rate/numeric | SmartPlaytimePredictServiceImpl window | S3 | 47.7.3 |
| `2 consecutive watch_ratio < 0.15` | threshold/rate/numeric | skip-momentum condition 1 | S3 | 47.7.3 |
| `swipe velocity > 3.0 px/ms` | threshold/rate/numeric | skip-momentum condition 2 | S3 | 47.7.3 |
| `cached_item_count <= 3` | threshold/rate/numeric | buffer-at-risk condition for early request | S3 | 47.7.3 |
| `pull_type = 4` | threshold/rate/numeric | early/emergency batch request fired | S3 | 47.7.3 |
| `lt prefetch: first 100 KiB chunk only, 1 video ahead` | threshold/rate/numeric | short-dwell prefetch policy | S3 | 47.7.3 |
| `gt prefetch: multiple chunks up to ~2 MiB, 3 videos ahead` | threshold/rate/numeric | long-dwell prefetch policy | S3 | 47.7.3 |
| `battery < 15%: single 100 KiB chunk, 1 video ahead` | threshold/rate/numeric | low-battery prefetch policy | S3 | 47.7.3 |
| `drowsy confirmed: prefetch halted` | threshold/rate/numeric | drowsy prefetch policy | S3 | 47.7.3 |
| `GET /aweme/v1/feed/` | file/endpoint | feed call (as stated) via libsscronet.so | S3 | 47.7.3 |
| `libsscronet.so` | file/endpoint | native network stack | S3 | 47.7.3 |
| `libcms.so / libmetasec_ml.so` | file/endpoint | native security / request-signing components | S3 | 47.7.3 |
| `SmartFeedPreloadServiceImpl.java / SmartFeedLoadMoreServiceImpl.java / SmartPlaytimePredictServiceImpl.java` | file/endpoint | evidence files | S3 | 47.7.3 |
| `refs-preload-interface.json / refs-loadmore-interface.json` | file/endpoint | evidence files | S3 | 47.7.3 |
| `PlayerController-fallback.java` | file/endpoint | evidence file | S3 | 47.7.3 |
| `SmartOHRServiceImpl.java` | file/endpoint | evidence file | S3 | 47.7.3 |
| `Play(watchRatio,swipePxPerMs)` | author-example (NOT TikTok) | author example data class | S3 | 47.7.3 |
| `FeedPrefetcher(window=10) / recent / onVideoLeft() / skipMomentum() / decide(bufferDepth,batteryPct,drowsy)` | author-example (NOT TikTok) | author example prefetcher | S3 | 47.7.3 |
| `Action.Pause / Action.FetchBatchNow(reason='skip_momentum') / Action.Prefetch(chunks,ahead)` | author-example (NOT TikTok) | author example actions; else-branch chunks=8,ahead=3 is author's | S3 | 47.7.3 |
| `IByteNNSpi` | class/interface | abstract interface in main DEX, no concrete impl there | S4 | 47.7.3 |
| `IGeminiNanoSpi` | class/interface | abstract interface in main DEX | S4 | 47.7.3 |
| `com.ss.android.ugc.aweme.ml.bytenn.ByteNNServiceSpiImpl` | class/interface | concrete impl loaded by name via DexClassLoader | S4 | 47.7.3 |
| `DexClassLoader` | class/interface | Android dynamic loader over disguised .so (platform/reconstructed) | S4 | 47.7.3 |
| `SecurityException` | class/interface | Android 14+ dynamic-code read-only violation (platform) | S4 | 47.7.3 |
| `com.zhiliaoapp.musically` | package | TikTok Android package name | S4 | 47.7.3 |
| `client_ai_download` | model/task/feature | code path fetching model weights after install | S4 | 47.7.3 |
| `QK4_0 / QK8_0` | model/task/feature | quantization types in libbytennllm.so symbols | S4 | 47.7.3 |
| `nativeLibraryDir` | field/variable/param | app native library directory (platform/reconstructed) | S4 | 47.7.3 |
| `df_opt` | field/variable/param | optimized-dex dir name in reconstructed bridge | S4 | 47.7.3 |
| `disguisedSo / optDir / dfLoader / implClass / byteNNSpi` | field/variable/param | reconstructed bridge locals | S4 | 47.7.3 |
| `bytenn::llm::QuantizationType::QK4_0` | method/function | recovered symbol | S4 | 47.7.3 |
| `bytenn::llm::QuantizationType::QK8_0` | method/function | recovered symbol | S4 | 47.7.3 |
| `bytenn::llm::KVCacheManager::allocateCache` | method/function | recovered symbol | S4 | 47.7.3 |
| `bytenn::llm::KVCacheManager::applySystemPromptCache` | method/function | recovered symbol | S4 | 47.7.3 |
| `bytenn::llm::OpenCLExecutionProvider::matmul_quantized_4bit` | method/function | recovered symbol | S4 | 47.7.3 |
| `loadClass() / getDeclaredConstructor().newInstance()` | method/function | reconstructed instantiation | S4 | 47.7.3 |
| `298 .so: 270 ELF64, 23 ZIP, 5 neither` | threshold/rate/numeric | lib/arm64-v8a/ audit | S4 | 47.7.3 |
| `ZIP magic 50 4B 03 04 (PK\x03\x04)` | threshold/rate/numeric | disguised DEX archives | S4 | 47.7.3 |
| `ELF magic 7f 45 4c 46 (\x7fELF)` | threshold/rate/numeric | genuine native libraries | S4 | 47.7.3 |
| `16,566 classes` | threshold/rate/numeric | decompiled from DEX in disguised archives | S4 | 47.7.3 |
| `QK4_0: 32 weights, 4 bits + 16-bit scale = 144 bits = 18 bytes, 4.5 bits/weight` | threshold/rate/numeric | block layout | S4 | 47.7.3 |
| `0.5B params ~281 MB (~268 MiB); 1B ~563 MB (~537 MiB); 1.5B ~844 MB (~805 MiB)` | threshold/rate/numeric | weights-only estimates, not shipped claims | S4 | 47.7.3 |
| `lib/arm64-v8a/` | file/endpoint | directory holding disguised + real .so files | S4 | 47.7.3 |
| `libdex_df_ship.so (13.5 MiB uncompressed)` | file/endpoint | ZIP of DEX files, example disguised archive | S4 | 47.7.3 |
| `libbytenn.so (2.14 MiB)` | file/endpoint | ByteNN NN inference runtime, real ELF | S4 | 47.7.3 |
| `libbytennllm.so (1.45 MiB; 1,525,504 bytes ~1.455 MiB)` | file/endpoint | LLM runtime, real ELF; weights separate download | S4 | 47.7.3 |
| `libByteAIDT.so (890 KiB)` | file/endpoint | decision-tree (XGBoost-style) inference engine, real ELF (exact casing) | S4 | 47.7.3 |
| `libsscronet.so (4.81 MiB)` | file/endpoint | Chromium-derived network stack | S4 | 47.7.3 |
| `libcms.so / libmetasec_ml.so` | file/endpoint | security / request-signing | S4 | 47.7.3 |
| `lib-directory-format-inventory.json` | file/endpoint | evidence file | S4 | 47.7.3 |
| `dynamic-features/inventory.json` | file/endpoint | evidence file | S4 | 47.7.3 |
| `recovered-ai-features-provenance.json` | file/endpoint | evidence file | S4 | 47.7.3 |
| `REPORT.md / selected-symbols.json / sizes.json` | file/endpoint | evidence files | S4 | 47.7.3 |
| `MAGIC dict {ELF,ZIP,DEX} audit script` | author-example (NOT TikTok) | author APK-audit example | S4 | 47.7.3 |
| `LX/1XL7 (ReRankCallback)` | class/interface | Java rerank callback; deletes/inserts via FullFeedFragmentPanel | S5 | 48.1.4 |
| `FullFeedFragmentPanel` | class/interface | feed panel mutated by rerank callback | S5 | 48.1.4 |
| `LX/03xs (PhotoSplitLoadStrategy)` | class/interface | Java side calling vod_playtime_prediction | S5 | 48.1.4 |
| `LX/1S6T` | class/interface | callback carrying preload_count | S5 | 48.1.4 |
| `LX/0BTT` | class/interface | Java Kairos side: CASPER/BTP_FEED/prediction_minutes etc. | S5 | 48.1.4 |
| `com.zhiliaoapp.musically` | package | package; versionCode 2024801040 | S5 | 48.1.4 |
| `tiktok.feed.fyp_api` | package | service serving POST /aweme/v2/feed/ | S5 | 48.1.4 |
| `Pitaya` | package | server-pushed on-device task system (minpy bytecode packages) | S5 | 48.1.4 |
| `minpy` | package | ByteDance Python VM for task handlers | S5 | 48.1.4 |
| `vod_playtime_prediction` | model/task/feature | task ttnativeml; sets photo-post preload count | S5 | 48.1.4 |
| `vod_playtime_prediction_v2_3.0` | model/task/feature | ByteNN model for vod_playtime_prediction | S5 | 48.1.4 |
| `playtime_prediction_android_v2` | model/task/feature | vod config desc | S5 | 48.1.4 |
| `hh_backtrack_predict` | model/task/feature | task ttnativeml; predicts swipe-back after first frame | S5 | 48.1.4 |
| `hh_backtrace_predict_1.0` | model/task/feature | ByteDT model, 140 trees (NOTE backtrace spelling vs task backtrack) | S5 | 48.1.4 |
| `hh_backtrack_v2_client_compact_other` | model/task/feature | hh config desc | S5 | 48.1.4 |
| `kairos_casper_next_open_predict` | model/task/feature | task ttnativeml; next-open prediction | S5 | 48.1.4 |
| `kairos_casper_next_open_predict_2.0` | model/task/feature | ByteNN model | S5 | 48.1.4 |
| `kairos_casper_two_stage_multihead_bytenn` | model/task/feature | kairos config desc | S5 | 48.1.4 |
| `permission_trigger` | model/task/feature | task minpy; prompt decision | S5 | 48.1.4 |
| `permission_trigger_auto_update_20260513_…` | model/task/feature | ByteNN model (name truncated with ellipsis in source) | S5 | 48.1.4 |
| `intelligence_push` | model/task/feature | task minpy; push CTR decision | S5 | 48.1.4 |
| `intelligence_push_ctr_xgb_20240823_1.0` | model/task/feature | ByteDT model, 45 inputs | S5 | 48.1.4 |
| `tiktok_fyp_rerank_group` | model/task/feature | task group; only task changing feed order, no model | S5 | 48.1.4 |
| `tiktok_showtime_live_gap` | model/task/feature | rerank subgroup (LIVE gap) | S5 | 48.1.4 |
| `tiktok_showtime_ad_gap` | model/task/feature | rerank subgroup (ad gap) | S5 | 48.1.4 |
| `exit_reason` | model/task/feature | task minpy, no model; scores 7 leaving reasons | S5 | 48.1.4 |
| `tt_real_time_feature` | model/task/feature | task minpy, no model; realtime features | S5 | 48.1.4 |
| `outer_realtime_feature` | model/task/feature | feature namespace in tt_real_time_feature | S5 | 48.1.4 |
| `client_feature_upload_pty` | model/task/feature | task minpy, no model | S5 | 48.1.4 |
| `dynamic_performance_score` | model/task/feature | Pitaya task producing dy_cur/dy_rec | S5 | 48.1.4 |
| `quick_share_button` | model/task/feature | nudge task using share_out_rank_score | S5 | 48.1.4 |
| `repost_guides` | model/task/feature | ByteDT task, 53 inputs | S5 | 48.1.4 |
| `innerpush_universal_trigger` | model/task/feature | in-app push trigger task | S5 | 48.1.4 |
| `innerpush_universal_cep_dsl` | model/task/feature | CEP DSL for innerpush triggers | S5 | 48.1.4 |
| `live_pull_video_lose_interest` | model/task/feature | innerpush trigger: LIVE push after negative behavior | S5 | 48.1.4 |
| `ttnativeml / minpy / group` | model/task/feature | task_type values in get_task | S5 | 48.1.4 |
| `bytenn / bytedt` | model/task/feature | model_type values in configs | S5 | 48.1.4 |
| `ByteNN / ByteDT` | model/task/feature | on-device runtimes (NN / decision tree) | S5 | 48.1.4 |
| `5.86.10` | field/variable/param | protobuf field: ranking action probabilities per item | S5 | 48.1.4 |
| `5.243 (ansaParam)` | field/variable/param | protobuf field: postrank queue data | S5 | 48.1.4 |
| `5.401.1` | field/variable/param | protobuf field: rec_* strings + play_time_prob_dist | S5 | 48.1.4 |
| `5.19.21` | field/variable/param | feed field: share_out_rank_score | S5 | 48.1.4 |
| `5.7.13` | field/variable/param | duration ms field (in ptpd analysis) | S5 | 48.1.4 |
| `finish / skip / like / dislike / follow / comment / click_comment` | field/variable/param | 5.86.10 probability keys | S5 | 48.1.4 |
| `share_out / share_in / head / cover / shoot / single_song_publish` | field/variable/param | 5.86.10 keys (head=tap avatar, cover=tap cover, shoot=make video) | S5 | 48.1.4 |
| `staytime_ds` | field/variable/param | 5.86.10 expected watch time | S5 | 48.1.4 |
| `click_playlist_entrance / trending_bar_click` | field/variable/param | 5.86.10 keys, 0 on all 65 items (16 keys total) | S5 | 48.1.4 |
| `rec_finish / rec_skip / rec_staytime` | field/variable/param | 5.401.1 rec_* strings | S5 | 48.1.4 |
| `play_time_prob_dist` | field/variable/param | watch-time distribution, e.g. [800,0.7872,2730.8865] | S5 | 48.1.4 |
| `assigned_queue_type / queue_rank / consume_rank / common_value_pct` | field/variable/param | ansaParam postrank fields | S5 | 48.1.4 |
| `model_scores {staytime,finish,skip,like,…}` | field/variable/param | ansaParam postrank model scores | S5 | 48.1.4 |
| `rank_rule_tag` | field/variable/param | ansaParam rule tags | S5 | 48.1.4 |
| `traffic_structure_info.postrank` | field/variable/param | ansaParam sub-path | S5 | 48.1.4 |
| `issue_exemption_info` | field/variable/param | 5.243 exemption stage info | S5 | 48.1.4 |
| `exemption_ids_post_rough_predict / _post_predict / _post_merge` | field/variable/param | exemption id lists (9/10/16 on 1 item) | S5 | 48.1.4 |
| `ltr_gwtd` | field/variable/param | field whose absence marks 273-pool items | S5 | 48.1.4 |
| `play_time` | field/variable/param | AppLog watch event | S5 | 48.1.4 |
| `duration / preload / trans_params` | field/variable/param | play_time fields; preload echoes server scores | S5 | 48.1.4 |
| `impr_id / group_id / author_id` | field/variable/param | play_time ids | S5 | 48.1.4 |
| `earphone_status / end_volume_pct / is_landscape_screen` | field/variable/param | play_time device fields | S5 | 48.1.4 |
| `pull_type / req_from` | field/variable/param | request query-string duplicates (values in thresholds) | S5 | 48.1.4 |
| `field 144 (client-context block)` | field/variable/param | request body context | S5 | 48.1.4 |
| `144.3.basic_feature` | field/variable/param | basic_feature object | S5 | 48.1.4 |
| `dy_cur / dy_rec` | field/variable/param | device performance score | S5 | 48.1.4 |
| `net_qua_lv` | field/variable/param | network quality level, e.g. 3 | S5 | 48.1.4 |
| `it` | field/variable/param | install time ms | S5 | 48.1.4 |
| `feed_dynamic_device_info_cla_keyboard_lang_list` | field/variable/param | keyboard languages, e.g. 'en, en-US, ' | S5 | 48.1.4 |
| `144.3.live_params.live_features` | field/variable/param | live features object | S5 | 48.1.4 |
| `rorf / rtsd / pfmf / ossf / rlisf` | field/variable/param | live_features counters; rorf 162 counters | S5 | 48.1.4 |
| `app_stay_dur_1d` | field/variable/param | rorf counter '6' meaning | S5 | 48.1.4 |
| `144.2.1.3 / 144.2.1.17` | field/variable/param | last item watch ms / resolution e.g. 1080*1920 | S5 | 48.1.4 |
| `field 26 / 34 / 37 / 38 / 143` | field/variable/param | held item ids / internet speed / ad features, recent items, last ad time (-1) | S5 | 48.1.4 |
| `wifi_only` | field/variable/param | get_task flag, '0' for all | S5 | 48.1.4 |
| `is_movable / score` | field/variable/param | rerank code objects | S5 | 48.1.4 |
| `is_ad / is_e_commerce / is_nature / sorted_ecpm` | field/variable/param | rerank names; organic items score 0 | S5 | 48.1.4 |
| `AB_enable_e_commerce_move / enable_e_commerce_move` | field/variable/param | e-commerce move flags (false live) | S5 | 48.1.4 |
| `_simple_m10n_score` | field/variable/param | rerank scoring; consts [null,0,0.9,1], sum(sorted_ecpm*0.9^position) | S5 | 48.1.4 |
| `real_timegap / t0 / t1` | field/variable/param | seconds since last ad vs rerank thresholds | S5 | 48.1.4 |
| `rerank_t0 / rerank_t1` | field/variable/param | live settings 1 / 30 | S5 | 48.1.4 |
| `enable_move_down` | field/variable/param | live setting false | S5 | 48.1.4 |
| `modify_live_gap_action = delete_v2_gap0` | field/variable/param | live setting | S5 | 48.1.4 |
| `i18n_dislike_no_ad_short_interval` | field/variable/param | ad-drop interval after dislike/report | S5 | 48.1.4 |
| `feature_list` | field/variable/param | vod config feature list, 108 inputs | S5 | 48.1.4 |
| `play_time_0..play_time_9 / skip_0..skip_9` | field/variable/param | vod last-10-plays features | S5 | 48.1.4 |
| `p_duration_0.. / p_like_0..` | field/variable/param | vod predicted-duration/like features (truncated ranges) | S5 | 48.1.4 |
| `u_clk_like_cnt / u_fav_cnt / u_following_cnt / u_vv_cnt` | field/variable/param | vod user-count features | S5 | 48.1.4 |
| `rec_staytime / rec_skip / rec_finish / rec_like_model_score` | field/variable/param | vod server-score inputs | S5 | 48.1.4 |
| `play_time_prob_dist_0_0 …` | field/variable/param | vod distribution inputs (truncated) | S5 | 48.1.4 |
| `preload_count` | field/variable/param | vod callback output | S5 | 48.1.4 |
| `outputs [{lbin: 0.8, [^0, ^1]}]` | field/variable/param | hh binary output spec | S5 | 48.1.4 |
| `f_play_play_time_0..9 / f_play_skip_* / f_play_dislike_* / f_play_volume_level_*` | field/variable/param | hh history features | S5 | 48.1.4 |
| `f_play_rec_finish/skip/staytime_0..9` | field/variable/param | hh server-score history features | S5 | 48.1.4 |
| `traffic_byte_rx / traffic_byte_tx / cur_speed / net_quality_lv / fyp_played_cnt_today` | field/variable/param | hh device/network features | S5 | 48.1.4 |
| `play_first_frame / homepage_hot / homepage_hot_new_video_slide` | field/variable/param | hh trigger event / surface / training-upload event | S5 | 48.1.4 |
| `app_start_count_l10080_min` | field/variable/param | kairos standardized input (starts in last 7 days) | S5 | 48.1.4 |
| `CASPER / BTP_FEED` | field/variable/param | kairos Java tags | S5 | 48.1.4 |
| `prediction_minutes / cold_start_prob / app_next_open_predict` | field/variable/param | kairos outputs/names | S5 | 48.1.4 |
| `history_retention_days / prediction_horizon_hours` | field/variable/param | kairos settings 42 / 24 | S5 | 48.1.4 |
| `on_device_ml_feature_house_label` | field/variable/param | AppLog training-label event (project kairos) | S5 | 48.1.4 |
| `minutes_to_next_target_event` | field/variable/param | kairos label field | S5 | 48.1.4 |
| `kairos_service_config / tracking_sample_rate` | field/variable/param | separate kairos setting, 0.05 | S5 | 48.1.4 |
| `exit_reason_score` | field/variable/param | AppLog event from exit_reason | S5 | 48.1.4 |
| `memory / heat / battery / jank / network / dislike / fatigue` | field/variable/param | exit_reason candidate reasons | S5 | 48.1.4 |
| `mem_usage / battery_temperature / battery_pct / drop_frame_count / net_quality_lv` | field/variable/param | exit_reason inputs | S5 | 48.1.4 |
| `baseline_half_life_ms` | field/variable/param | exit_reason baseline half-life | S5 | 48.1.4 |
| `fatigue_ratio = day_view_time / average_day_view_time` | field/variable/param | fatigue reason formula | S5 | 48.1.4 |
| `pred_class / ctr_threshold / business_settings` | field/variable/param | permission_trigger decision | S5 | 48.1.4 |
| `freq_control / exit_control / exit_control_general` | field/variable/param | permission_trigger gates | S5 | 48.1.4 |
| `to_cloud_features / did / pop_up_type / push_permission_popup_recent_50` | field/variable/param | permission_trigger upload features | S5 | 48.1.4 |
| `pitaya_global.feature_upload_sample_rate` | field/variable/param | feature upload sample rate =1 | S5 | 48.1.4 |
| `device_type / memory_total / is_charging / battery` | field/variable/param | intelligence_push inputs (45 total) | S5 | 48.1.4 |
| `share_out_rank_score / share_rate_pct` | field/variable/param | quick_share_button server score vs local percentile | S5 | 48.1.4 |
| `enter_from=fyp / repost_initiate_score` | field/variable/param | repost_guides server-score use on For You | S5 | 48.1.4 |
| `TRIGGER_SOURCE_MAP` | field/variable/param | innerpush trigger map | S5 | 48.1.4 |
| `skip_video / cold_launch / warm_start / hot_start` | field/variable/param | innerpush trigger sources | S5 | 48.1.4 |
| `negative_behavior_count / delay_time / time_window / mocked_event_not_exist` | field/variable/param | live_pull_video_lose_interest DSL fields | S5 | 48.1.4 |
| `ms_favorite / ms_head / ms_follow / ms_dislike / ms_finish / ms_staytime / ms_click_comment` | field/variable/param | author fit feature names over model_scores | S5 | 48.1.4 |
| `postrank_qt_video_consumption` | enum/label/tag | rank_rule_tag, 18/18 items | S5 | 48.1.4 |
| `postrank_vc_topN` | enum/label/tag | rank_rule_tag; 37 at consume_rank 1-16, 27 untagged 17-239 | S5 | 48.1.4 |
| `Poor Quality Content\|PQC_Grade2_WholePlatform` | enum/label/tag | rank_rule_tag, 6/18, still served | S5 | 48.1.4 |
| `Normal/HC` | enum/label/tag | rank_rule_tag, 5/18 | S5 | 48.1.4 |
| `US_survey_inappropriate_tag` | enum/label/tag | rank_rule_tag, 3/18 | S5 | 48.1.4 |
| `US_survey_inappropriate_disgusting_tag` | enum/label/tag | rank_rule_tag, 2/18 | S5 | 48.1.4 |
| `AuthorGov_Unoriginal_Grade2_WholePlatform` | enum/label/tag | rank_rule_tag, 1/18 | S5 | 48.1.4 |
| `postrank_qt_local_service` | enum/label/tag | queue-6 item tag | S5 | 48.1.4 |
| `[Down] normal down / [Ori] normal ori / [Up] normal up` | enum/label/tag | rerank branches vs t0/t1 | S5 | 48.1.4 |
| `[Ori] brand ad / [Ori] video buffer / [Ori] skip all` | enum/label/tag | rerank no-move branches | S5 | 48.1.4 |
| `versionCode 2024801040` | threshold/rate/numeric | 48.1.4 build | S5 | 48.1.4 |
| `SHA256 abef1769a45b4045961f94c3f26bd8cb3a9ea1ab17fc8d7a65d9b5b61ff5be4c` | threshold/rate/numeric | APK hash | S5 | 48.1.4 |
| `~70 tasks; 95 handler zips; 30 model files; 472 bytecode modules` | threshold/rate/numeric | get_task package counts | S5 | 48.1.4 |
| `18 installed after 4 min logged out` | threshold/rate/numeric | task install observation | S5 | 48.1.4 |
| `.bd: 16-byte header, magic d4 07 0d 0a, CPython 3.8 marshal, unknown opcode 35` | threshold/rate/numeric | Pitaya package format | S5 | 48.1.4 |
| `rerank: last 30 feed items` | threshold/rate/numeric | rerank lookback | S5 | 48.1.4 |
| `rerank_t0=1, rerank_t1=30 (s); ad pulled forward after 30 s without one` | threshold/rate/numeric | live rerank settings | S5 | 48.1.4 |
| `i18n_dislike_no_ad_short_interval = 600 s` | threshold/rate/numeric | unshown ads dropped after dislike/report | S5 | 48.1.4 |
| `hh threshold 0.8 (lbin); 531 features; feature set 33721344139012` | threshold/rate/numeric | hh_backtrack config | S5 | 48.1.4 |
| `hh trigger +2000 ms after play_first_frame` | threshold/rate/numeric | hh inference timing | S5 | 48.1.4 |
| `vod 108 inputs; last 10 plays` | threshold/rate/numeric | vod feature count/window | S5 | 48.1.4 |
| `kairos 38 standardised inputs; standardize app_start_count_l10080_min mean 110.865570 sd 112.658928` | threshold/rate/numeric | kairos config | S5 | 48.1.4 |
| `kairos label sample rate 1; 15 events in 11-min session; 48 inputs + label` | threshold/rate/numeric | on_device_ml_feature_house_label (48 vs 38 inputs: see disagreements) | S5 | 48.1.4 |
| `history_retention_days 42; prediction_horizon_hours 24` | threshold/rate/numeric | kairos settings | S5 | 48.1.4 |
| `tracking_sample_rate 0.05` | threshold/rate/numeric | kairos_service_config (separate from label rate 1) | S5 | 48.1.4 |
| `exit_reason poll 300000 ms (5 min) + on backgrounding; baseline_half_life_ms 604800000 (7 days)` | threshold/rate/numeric | exit_reason timing | S5 | 48.1.4 |
| `exit percentile ladder [0.5, 0.53125, … 0.98, 0.99]` | threshold/rate/numeric | vs on-device baseline | S5 | 48.1.4 |
| `permission exit_control_general 86400 (s)` | threshold/rate/numeric | exit-control window | S5 | 48.1.4 |
| `intelligence_push 45 inputs; label window 7200 s` | threshold/rate/numeric | push model config | S5 | 48.1.4 |
| `quick_share max 7 shows/day; off 3 days after 7 ignored` | threshold/rate/numeric | share-button caps | S5 | 48.1.4 |
| `repost_guides 53 inputs` | threshold/rate/numeric | repost model size | S5 | 48.1.4 |
| `pull_type 8=load-more, 0/4=launch/refresh (observed)` | threshold/rate/numeric | S5 pull_type values (cf. S3 mapping) | S5 | 48.1.4 |
| `common_value_pct = k/180 (57 items) or k/273 (7, no ltr_gwtd)` | threshold/rate/numeric | postrank percentile rule | S5 | 48.1.4 |
| `max queue_rank: queue1 180, queue2 40, queue4 265; 14 queue ids` | threshold/rate/numeric | postrank queues | S5 | 48.1.4 |
| `assigned_queue_type 2 in 63/64, 6 in 1/64` | threshold/rate/numeric | postrank assignment | S5 | 48.1.4 |
| `play_time_prob_dist [800, shape, scale] by duration bucket; empty <~2 s` | threshold/rate/numeric | duration prior guess | S5 | 48.1.4 |
| `live_pull: 2 dislike/click_report in 5 s, then 15 s timer` | threshold/rate/numeric | innerpush LIVE trigger (author guess) | S5 | 48.1.4 |
| `POST /aweme/v2/feed/` | file/endpoint | feed endpoint (protobuf) | S5 | 48.1.4 |
| `/on_device_ml/api/get_task` | file/endpoint | Pitaya task list/download endpoint | S5 | 48.1.4 |
| `/tiktok/feed/offline/v2` | file/endpoint | offline feed; 8 of 27 held ids in one request | S5 | 48.1.4 |
| `classes*.dex` | file/endpoint | app DEX files | S5 | 48.1.4 |
| `KDKDGEBEGELEKDKD.bd -> __init__` | file/endpoint | ciphered package filename | S5 | 48.1.4 |
| `HEYDBEVDDEUDNE.bd -> handler` | file/endpoint | ciphered package filename | S5 | 48.1.4 |
| `pitaya-read/vod_playtime_prediction/config.json` | file/endpoint | vod config path | S5 | 48.1.4 |
| `pitaya-read/hh_backtrack_predict/config.json` | file/endpoint | hh config path | S5 | 48.1.4 |
| `pitaya-read/kairos_casper_next_open_predict/config.json` | file/endpoint | kairos config path | S5 | 48.1.4 |
| `pitaya-read/tiktok_showtime_ad_gap/item.pyc.txt / list_value.pyc.txt / handler.pyc.txt` | file/endpoint | rerank disassembly files | S5 | 48.1.4 |
| `pitaya-read/exit_reason/handler.pyc.txt` | file/endpoint | exit_reason disassembly | S5 | 48.1.4 |
| `pitaya-read/innerpush_universal_trigger/const_config.pyc.txt` | file/endpoint | innerpush consts | S5 | 48.1.4 |
| `pitaya-read/innerpush_universal_cep_dsl/cep.json` | file/endpoint | innerpush DSL | S5 | 48.1.4 |
| `tiktok-s7-feed.plain.jsonl / agents2/items.csv / agents2/fit_report.txt / agents2/fit_results.json` | file/endpoint | author capture/analysis files | S5 | 48.1.4 |
