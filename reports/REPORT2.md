# Static Reverse-Engineering Report: TikTok Android v47.9.3 (`com.zhiliaoapp.musically`)

**Seat:** Neon (builder/researcher)  
**Mode:** Static analysis ONLY (no installation, no execution, no uploads)  
**Target Binary:** `/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk`

---

## 0. Binary Provenance & Hash Verification

- **File:** `/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk`
- **Observed Size:** `443,404,470` bytes (matches pinned `443,404,470` bytes)
- **Observed SHA-256:** `36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48`
- **Pinned SHA-256:** `36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48`
- **Verification Status:** **MATCH**
- **Base Manifest Metadata (`com.zhiliaoapp.musically.apk::AndroidManifest.xml`):**
  - `package`: `com.zhiliaoapp.musically`
  - `versionName`: `47.9.3` (`versionCode`: `2024709030`)
  - `minSdkVersion`: `23`, `targetSdkVersion`: `36`, `compileSdkVersion`: `36`

---

## 1. Split APK Inventory & Signing Certificate

### 1.1 Archive Overview
The XAPK is a pure ZIP archive containing **280 split APKs** (`0` non-APK entries):

| Category | Split Count | Total Uncompressed APK Bytes | Contents Summary |
|---|---:|---:|---|
| Base APK (`com.zhiliaoapp.musically.apk`) | 1 | 71,215,216 | 15 `.dex` (130.2 MB), 515 `assets/` (7.23 MB), `AndroidManifest.xml` |
| DEX-only dynamic feature splits | 19 | 93,189,824 | `df_a_dex.apk` (91,580,418 B; 29 `.dex`, 257.5 MB) + 18 small `df_*` splits (1 `.dex` each, 1.2–3.5 KB/dex) |
| `arm64_v8a` native splits | 33 | 132,040,617 | 300 `.so` entries (incl. 26 ZIP-packed `libdex_*.so` DEX containers) |
| `armeabi_v7a` native splits | 33 | 122,145,122 | 298 `.so` entries (incl. 26 ZIP-packed `libdex_*.so` DEX containers) |
| Non-locale asset dynamic-feature splits | 7 | 12,196,551 | `df_ccdc_impl_ocr.apk`, `df_camera_biz.apk`, `df_ship.apk`, `df_pipo_bnpl.apk`, `df_im_bootfinish.apk`, `df_live_cast.apk`, `df_pitaya.apk` |
| Locale / density / stub splits | 187 | 49,779,252 | Localized `config.*.apk` resources/strings, density splits, empty stubs |
| **Total** | **280** | **480,566,582** | **62 top-level `.dex`, 598 `.so` (incl. 28 unique packed `.dex`), 762 `assets/`** |

### 1.2 Major Code, Native, and Non-Locale Asset Splits

| Split APK | Size (bytes) | `.dex` | `.so` | `assets/` | Notes |
|---|---:|---:|---:|---:|---|
| `df_a_dex.apk` | 91,580,418 | 29 | 0 | 0 | Primary dynamic DEX payload (257.5 MB uncompressed DEX) |
| `com.zhiliaoapp.musically.apk` | 71,215,216 | 15 | 0 | 515 | Base APK; 2 `.model` assets, core feed/ML/Wire proto DEX |
| `config.arm64_v8a.apk` | 53,177,251 | 0 | 195 | 0 | Core native libs (`libbytenn.so`, `libcybertron_base.so`, `libpreload.so`, etc.) |
| `config.armeabi_v7a.apk` | 50,023,642 | 0 | 194 | 0 | 32-bit ARM counterpart |
| `df_ship.config.arm64_v8a.apk` | 21,412,854 | 0 | 35 | 0 | `libbytennllm.so`, `libclient_ai_impl_df_jni.so`, `libdex_df_ship.so` (14 MB ZIP/DEX) |
| `df_camera.config.arm64_v8a.apk` | 19,883,180 | 0 | 10 | 0 | Camera / effect native libs (`libeffect_plugin.so`) |
| `df_ship.config.armeabi_v7a.apk` | 19,659,756 | 0 | 34 | 0 | 32-bit ARM counterpart |
| `df_camera.config.armeabi_v7a.apk` | 17,282,240 | 0 | 10 | 0 | 32-bit ARM counterpart |
| `df_pitaya.config.arm64_v8a.apk` | 7,226,850 | 0 | 15 | 0 | On-device AI runtime: Pitaya, Python/MicroPython, NumPy/OpenCV, ByteAINN/DT |
| `df_pitaya.config.armeabi_v7a.apk` | 6,628,864 | 0 | 15 | 0 | 32-bit ARM counterpart |
| `df_vmsdk.config.arm64_v8a.apk` | 6,230,517 | 0 | 2 | 0 | Lynx / VM runtime |
| `df_ccdc_impl_ocr.apk` | 5,552,402 | 0 | 0 | 14 | 11 Microblink BlinkCard `.rtttl` OCR models + license |
| `df_vmsdk.config.armeabi_v7a.apk` | 5,509,625 | 0 | 2 | 0 | 32-bit ARM counterpart |
| `df_camera_biz.config.{arm64,armeabi}.apk` | 5,132,720 ea | 0 | 1 | 0 | `libdex_df_camera_biz.so` (13.98 MB ZIP-packed DEX) |
| `df_camera_biz.apk` | 4,422,122 | 0 | 0 | 13 | `ep_plugin_mock.epmock` + background PNGs |
| `df_live_quic.config.arm64_v8a.apk` | 2,843,196 | 0 | 3 | 0 | Live QUIC transport |
| `df_im_bootfinish.config.arm64_v8a.apk` | 2,118,067 | 0 | 1 | 0 | `libdex_df_im_bootfinish.so` (5.99 MB ZIP-packed DEX) |
| `df_search_biz.config.arm64_v8a.apk` | 1,704,368 | 0 | 1 | 0 | `libdex_df_search_biz.so` (4.58 MB ZIP-packed DEX) |
| `df_live_cast.config.arm64_v8a.apk` | 1,667,716 | 0 | 4 | 0 | Live casting + `libdex_df_live_cast.so` |
| `df_ship.apk` | 1,585,465 | 0 | 0 | 59 | Fonts, Lottie JSONs, snapboost lists |
| `df_ccdc_impl_ocr.config.arm64_v8a.apk` | 1,221,118 | 0 | 2 | 0 | `libBlinkCard.so` + `libdex_df_ccdc_impl_ocr.so` |
| `df_gemini_nano.config.arm64_v8a.apk` | 172,465 | 0 | 1 | 0 | `libdex_df_gemini_nano.so` (`IGeminiNanoSpi`) |

### 1.3 Signing Certificate
`keytool`, `jarsigner`, and `apksigner` are not installed on this host. Certificate details were extracted from `META-INF/BNDLTOOL.RSA` (PKCS#7 JAR v1 signature block) using `openssl pkcs7 -inform DER -print_certs | openssl x509`:

- **Subject / Issuer (self-signed):** `C = 86, ST = Shanghai, L = Shanghai, O = musical.ly Inc., OU = android, CN = musical.ly`
- **Validity:** `Apr 28 04:27:17 2015 GMT` to `Apr 21 04:27:17 2040 GMT`
- **SHA-1 Fingerprint:** `D7:9F:7C:B8:50:9A:5E:7E:71:C4:F2:AF:CF:B7:5E:A8:C8:71:77:CA`
- **SHA-256 Fingerprint:** `90:41:80:3E:91:BC:B8:14:B4:B4:39:9F:B5:C8:5A:91:64:0B:75:5E:5E:8B:A7:68:13:81:4B:F4:CF:2A:B5:BA`
- **Cross-split check:** Identical X.509 SHA-256 fingerprint verified across 5 sampled major splits (`com.zhiliaoapp.musically.apk`, `df_a_dex.apk`, `config.arm64_v8a.apk`, `df_pitaya.config.arm64_v8a.apk`, `df_ccdc_impl_ocr.apk`).
- **Limitation:** Full cryptographic signature verification (v1 JAR digest verification and APK Signature Scheme v2/v3/v4 blocks) was not performed (`apksigner` unavailable; verification status: **UNKNOWN**).

---

## 2. Target String Census & Search Coverage

### 2.1 Search Method & Coverage
- **Top-level DEX:** All **62 `.dex` files** across **20 split APKs** (`387,766,144` bytes). Parsed each DEX `string_ids` / `string_data_item` table directly in Python, one DEX at a time.
- **Packed DEX inside `.so`:** Discovered **52** non-ELF `.so` files with ZIP magic (`504b0304`, named `libdex_df_*.so` across arm64-v8a/armeabi-v7a). Deduplicated by `(basename, size)` to **26 unique ZIP containers**, unpacked and scanned all **28 inner `.dex` files** (`47,777,564` bytes). Total DEX coverage: **90 unique DEX files (`435,543,708` bytes)**.
- **Native libraries:** All **598 `.so` files** across **66 ABI split APKs** (`591,204,140` bytes) scanned as raw bytes (case-sensitive and case-insensitive).
- **Opaque non-ELF `.so` gap:** **12** `.so` files (6 per ABI) are neither ELF nor ZIP: `liblynxsuit.so`, `liblynxsuit2.so`, `liblynxsuit3.so`, `liblynxsuit4.so`, `libmedia.so` (magic `7f4b4f4d` = `\x7fKOM`) and `libnterp_blacklist.so` (magic `4e424c31` = `NBL1`). Raw byte scans ran on them, but any compressed/encoded payloads inside `\x7fKOM` were not decoded.

### 2.2 Exact String Hits Table (Required Terms)

| Term | Top-Level DEX Hits (exact / ci) | Packed `libdex_*.so` DEX | Native `.so` Hits (exact / ci) | Containing Split + DEX / Lib & Representative Matches |
|---|---:|---:|---:|---|
| `lie_down_percent` | 1 / 1 (1 dex) | 0 | 0 / 0 | `com.zhiliaoapp.musically.apk::classes4.dex` (`lie_down_percent`) |
| `walking_percent` | 1 / 1 (1 dex) | 0 | 0 / 0 | `com.zhiliaoapp.musically.apk::classes4.dex` (`walking_percent`) |
| `static_percent` | 1 / 1 (1 dex) | 0 | 0 / 0 | `com.zhiliaoapp.musically.apk::classes4.dex` (`static_percent`) |
| `by_car_percent` | 1 / 1 (1 dex) | 0 | 0 / 0 | `com.zhiliaoapp.musically.apk::classes4.dex` (`by_car_percent`) |
| `har_predict` | 2 / 2 (1 dex) | 0 | 0 / 0 | `com.zhiliaoapp.musically.apk::classes4.dex` (`har_predict`, `enable_har_predict`) |
| `real_time_client_info` | 6 / 6 (4 dex) | 0 | 0 / 0 | `com.zhiliaoapp.musically.apk::classes4.dex` (`real_time_client_info`, `real_time_client_info_v2`), `classes5.dex` (`feed_query_real_time_client_info`); `df_a_dex.apk::classes6.dex`, `classes15.dex` |
| `play_time_predict` | 7 / 7 (3 dex) | 0 | 0 / 0 | `com.zhiliaoapp.musically.apk::classes4.dex` (`play_time_predict`, `enable_play_time_predict`, `fast_play_time_predict`, `slow_play_time_predict`, `play_time_prediction_score_map`), `classes6.dex`, `classes9.dex` (`play_time_predict_by_DT`). Note: `playtime_predict` also hits `classes5/6/9.dex` and `libpreload.so` (`vod_playtime_prediction`) |
| `ActivityPrediction` | **0 / 0** | **0** | **0 / 0** | **NOT FOUND** across all 90 DEX files & 598 `.so` libs |
| `HandednessPrediction` | **0 / 0** | **0** | **0 / 0** | **NOT FOUND** across all 90 DEX files & 598 `.so` libs (note: `handedness` also 0 hits; internal name is `ohr_predict` / `SmartOHRService`) |
| `enhance_drowsy` | 2 / 2 (1 dex) | 0 | 0 / 0 | `com.zhiliaoapp.musically.apk::classes6.dex` (`enhance_drowsy`, `enhance_drowsy_confirm_count`) |
| `drowsy` | 2 / 6 (1 dex) | 0 | 0 / 0 | `com.zhiliaoapp.musically.apk::classes6.dex` (`enhance_drowsy`, `enhance_drowsy_confirm_count`, `enhanceDrowsyConfirmCount`, `getEnhanceDrowsyConfirmCount`, `setEnhanceDrowsyConfirmCount`) |
| `lost_focus` | 2 / 2 (2 dex) | 0 | 0 / 0 | `com.zhiliaoapp.musically.apk::classes7.dex` (`enable_pitaya_lost_focus`), `df_a_dex.apk::classes24.dex` (`lost_focus`) |
| `live_pull` | 12 / 14 (6 dex) | 0 | 0 / 16 (2 libs) | `com.zhiliaoapp.musically.apk::classes5/10/11/12/14.dex` (`live_pull_sdk_get_data_interval`, `ttlive_pullstream`, `top_live_pull_down_optimize`, `scene_FirstLive_PullStream`), `df_a_dex.apk::classes22.dex`; `config.{arm64_v8a,armeabi_v7a}.apk::libpreload.so` (`LIVE_PULL_EVENT_OF_START_PLAY`, etc.) |
| `rec_skip` | 5 / 5 (3 dex) | 0 | 2 / 2 (2 libs) | `com.zhiliaoapp.musically.apk::classes4.dex` (`rec_skip`, `onPlayPrepare: rec_skip:`), `df_a_dex.apk::classes22.dex`, `classes24.dex`; `config.{arm64_v8a,armeabi_v7a}.apk::libcybertron_base.so` |
| `rec_finish` | 7 / 7 (3 dex) | 0 | 2 / 2 (2 libs) | `com.zhiliaoapp.musically.apk::classes3.dex` (SQLite `cold_cache_mode_feed_pb` column `rec_finish`), `classes4.dex`, `df_a_dex.apk::classes24.dex` (`rec_finish`, `rec_finish_weight`); `libcybertron_base.so` |
| `rec_like` | 1 / 1 (1 dex) | 0 | 2 / 2 (2 libs) | `df_a_dex.apk::classes24.dex` (`rec_like_model_score`); `config.{arm64_v8a,armeabi_v7a}.apk::libcybertron_base.so` (`rec_like_model_score`) |
| `rec_follow` | 3 / 3 (3 dex) | 0 | 2 / 2 (2 libs) | `com.zhiliaoapp.musically.apk::classes5.dex`, `df_a_dex.apk::classes22.dex`, `classes24.dex`; `config.{arm64_v8a,armeabi_v7a}.apk::libcybertron_base.so` |
| `raw_keyword` | 1 / 1 (1 dex) | 0 | 0 / 0 | `df_a_dex.apk::classes6.dex` (`raw_keyword`) |
| `predicted_age_group` | 5 / 5 (4 dex) | 0 | 2 / 2 (2 libs) | `com.zhiliaoapp.musically.apk::classes3/4/13.dex` (`predicted_age_group`), `df_a_dex.apk::classes29.dex` (`predicted_age_group_classifier_latest`, `m_predicted_age_group_classifier_latest`); `config.{arm64_v8a,armeabi_v7a}.apk::libcybertron_base.so` |
| `ByteNN` / `bytenn` | 6 / 76 (15 dex); lower 68 | 3 packed dex | 885 / 2603 (48 libs: 24/ABI) | `com.zhiliaoapp.musically.apk::classes{,2,5,6,7,9,14,15}.dex`, `df_a_dex.apk` (7 dex), `libdex_df_ship.so!classes{,2}.dex`, `libdex_df_gemini_nano.so!classes.dex`; `libbytenn.so`, `libbytennwrapper.so`, `libbytennllm.so`, `libbytennllm-jni.so`, `libByteAINN.so`, `libAndroidPitayaCore.so`, etc. |

### 2.3 Supplemental Claim-Related Strings
- `ohr_predict` (3 dex: `classes4.dex`, `classes10.dex`, `df_a_dex::classes16.dex`); `cur_ohr` (7 dex), `SmartOHRService` (10 dex)
- `next_open` (5 dex, 9 hits): `app_next_open_predict`, `kairos_next_open_prediction_v1`, `kairos_casper_next_open_predict`, `kairos_next_open_predict_config`, `ml_kairos_next_open_accuracy`
- `smart_har_ml` (`classes4.dex`, `classes5.dex`), `har_service_android` (`classes5.dex`), `har_status` (6 dex), `cur_har` (5 dex)
- `live_push` (26 dex, 88 hits; 2 libs, 6 hits)
- `doze_off` / `dozed` / `reopen_predict` / `skip_predict` / `urgent_batch`: **0 hits** across all 90 DEX and 598 `.so` libs

---

## 3. Structural Context Around Top Hits

### 3.1 Lexicographic String-Table Neighbors (`com.zhiliaoapp.musically.apk::classes4.dex`)
- Around `lie_down_percent` (string_id `54532`): `libra_function_flag`, `librarian`, `librarian_origin`, **`lie_down_percent`**, `life_story_block`, `lifecycle`, `lifecycleRegistry`
- Around `har_predict` (string_id `51236`): `handlerOptimizeMode`, `handler_delegate$lambda$0`, `har-service`, `har_android`, **`har_predict`**, `har_type`, `hard_code_release`
- Around `real_time_client_info_v2` (string_id `60278`): `real_time_actions`, `real_time_bubble_trigger`, `real_time_client_info`, **`real_time_client_info_v2`**, `real_time_enable`, `real_time_report_of_new_user`, ..., `realtime_client_info_ttm`, `realtime_client_info_v3`

### 3.2 Exact Wire Protobuf & Class Hierarchy (`com.zhiliaoapp.musically.apk::classes4.dex`)
Cross-referencing `field_ids` and annotations in `classes4.dex` proves that `lie_down_percent`, `walking_percent`, `static_percent`, `by_car_percent`, `har_predict`, `ohr_predict`, `play_time_predict`, and `real_time_client_info_v2` are **Square Wire Protobuf (`com.squareup.wire.ProtoAdapter`) message fields** inside a feed-request schema:

- **`LX/064L;`** (211-field Wire request message; includes `batch_num`, `batch_num_all`, `pull_type`, `count`, `play_num`, `aweme_id`, `session_id`, `client_ai_download_json_str`, `vod_behavior_string`, `volume`, `sound_output_device`, `real_time_actions`, `real_time_client_info: String`, **`real_time_client_info_v2: LX/06j2;`**, `realtime_client_info_v3: String`, `realtime_client_info_ttm: Integer`):
  - **`LX/06j2;`** (`real_time_client_info_v2`, 7 data fields + `ADAPTER`):
    - **`device_info: LX/06Xe;`**
    - `consumption_data: LX/06aa;` (`batch_num`, `play_num`, `day_view_time`, `consumption_items`, `un_consumed_list`, `last_play_lives`, `last_show_lives`, `refresh_trigger_signal: LX/06tR;`, etc.)
    - `pitaya_info: String`
    - `publish_signal: LX/06tn;` (`context_info`, `publish_seq`)
    - `query_info: LX/06iz;` (`avg_init_fetch_cost`, `avg_loadmore_cost`, `client_cache_detail`)
    - `rec_sys_signals: List`
    - `search_signal: LX/06tg;` (`context_info`, `search_seq`)
  - **`LX/06Xe;`** (`device_info`, 29 data fields + `ADAPTER`):
    - **`har_predict: LX/06TX;`**
    - **`ohr_predict: LX/06T6;`**
    - **`play_time_predict: LX/06t1;`**
    - **`brightness: LX/06RR;`** (`env_light`, `screen_auto_mode`, `screen_brightness`)
    - `battery_pct`, `battery_temperature`, `is_charge`, `low_power_mode`
    - `stream_music_volume`
    - `camera_status`, `cpu_usage`, `gpu_usage`, `mem_avail`, `thermals_state`, `dark_mode`, `data_save_mode`, `font_scale`, `is_rtl`, `keyboard_languages`, `lite_mode`, `net_connect_type`, `net_quality_level`, `screen_dip`, `screen_dpi`, `screen_height`, `screen_rating`, `screen_resolution`, `screen_width`
    - `app_ads_detect_rsp: LX/06a0;` (`detect_status_bitmap_part1/2`, `install_status_bitmap_part1/2`, `version`)
  - **`LX/06TX;`** (`har_predict`, 4 `Double` fields + `ADAPTER`):
    - `by_car_percent`, **`lie_down_percent`**, `static_percent`, `walking_percent`
  - **`LX/06T6;`** (`ohr_predict` — One-Handed Recognition, 4 fields + `ADAPTER`):
    - `confidence`, `hand`, `left_percent`, `right_percent`
  - **`LX/06t1;`** (`play_time_predict`, 3 `Double` fields + `ADAPTER`):
    - `task0_gt2s`, `task1_gt8s`, `task2_gt12s`

### 3.3 Related Experiment Configs, Services & Native Feature Tables
- **`PerformanceParamsWithRequestConfig`** (`classes4.dex`): GSON-annotated toggle struct with `enable_har_predict`, `enable_play_time_predict`, `enable_battery_pct`, `enable_battery_temperature`, `enable_is_charge`, `enable_low_power_mode`, `enable_stream_music_volume`, `enable_cpu_usage`, `enable_gpu_usage`, `enable_mem_avail`, `enable_net_connect_type`, etc.
- **`SmartHARServiceImpl`** (`classes4.dex`): Methods `triggerSmartHarPredict`, `getLastResult`, `getLastOrientationResult`, `getLastEnvResult`, `getLastRangeMostStatus`; identifiers `HARService.getLastSensorMeanValueArray`, `sensor.enable:`, `useScreenStatus`, `har_android`, `smart_har_ml`, `download_cost`, `model_cost`.
- **`SmartOHRServiceImpl`** (`classes4.dex`) + **`OHRPitayaEngine`** (`classes9.dex`) + **`LX/06MI`** (`FeatureProducer`, `classes4.dex`): Identifiers `smart_ohr_service`, `ohr_android`, `cur_ohr_last_status`, `cur_ohr_last_result`, `hand`, `confidence`, `leftPercent`, `rightPercent`, `cur_ohr_last_coordinate_x/y`, `cur_har_last_left_right_att`, `cur_har_last_screen_up_down_att`, `cur_har_last_top_down_att`.
- **`SmartIdleDetectionServiceImpl`** & **`SmartIdleDetectionConfig`** (`classes6.dex`): Identifiers `enhance_drowsy`, `enhance_awake`, `enhance_drowsy_confirm_count`, `enhance_range_vote`, `enhance_weak_extra_gap_seconds`, `idle_detection_status`, `last_down_timestamp`, `cur_har_last_status`, `cur_har_last_support_status`, `cur_har_last_screen_up_down_att`, `cur_har_last_top_down_att`, `cur_har_last_left_right_att`, `skip_ohr_invalid`, `idle_detection_phone_weekday_hour_pairs`; sibling tracker `LX/0AV2` logs `ml_idle_detection_tick` with `har_status` and `sleep_state`.
- **`SmartFeedLoadMoreServiceImpl`** (`classes5.dex`): Methods `needCheckLoadMore`, `startSmartFeedLoadMoreJudge`; identifiers `feed_load_more_ml`, `left_videos_cnt`, `skipTimes:`, `skipCount:`, `lp_predict`, `pitaya_ml`, `mlsdk`, and hardcoded remote model URL `https://sf16-va.tiktokcdn.com/obj/ml-obj/loadmore_540_v3.zip`.
- **`SmartFeedPreloadServiceImpl`** (`classes5.dex`): Identifiers `playtime_ml`, `smart_preload_strategy_v2`, `obtainAiFastSlowPredict`, and hardcoded remote model URL `https://sf16-va.tiktokcdn.com/obj/ml-obj/global_10s_con_v3_70.zip?9205e03105620a400f1f0cfd6154f108`.
- **`InnerPushAIExp$AIConfig`** (`classes7.dex`) & **`LiveLostFocusComponent`** (`df_a_dex::classes24.dex`): `enable_pitaya_lost_focus`, `enable_inner_push_pitaya_register`, `lost_focus`, `lostfocus`.
- **`TypingRecommendationApi.getTypingRecommendation`** (`df_a_dex::classes6.dex`): Endpoint `im/typing_recommendation` with parameter annotations `raw_keyword`, `to_userid`, `chat_type`, `is_search`, `sticker_ab_json`, `in_house_tenor`, `scene`.
- **`LX/0AWm`** (`classes6.dex`) & **`LX/06MI`** (`classes4.dex`): `app_next_open_predict`, `kairos_next_open_prediction_v1`, `CASPER`, `prediction_minutes`, `expected_run_time_ms`, `app_start_predict_list`, `app_daily_first_start_predict_list`.
- **`libcybertron_base.so`** (`config.{arm64_v8a,armeabi_v7a}.apk`): Embedded JSON feature-group config containing:
  - `f_recommend_score`: `rec_staytime`, `rec_skip`, `rec_finish`, `rec_click_comment_model_score`, `rec_comment`, `rec_like_model_score`, `rec_dislike`, `rec_follow`, `rec_head`, `rec_cover` (also referenced in `df_a_dex::classes24.dex::LX/1MUj;` and `classes4.dex::MLDataCenterServiceImpl;`; `rec_finish` is a SQLite column in `cold_cache_mode_feed_pb`).
  - `f_solaria_portrait`: `device_score_raw`, `m_predicted_age_group_classifier_latest` (also queried in `df_a_dex::classes29.dex::AudioUserPortraitServiceFactory.getUserAgeGroup`, while `predicted_age_group` is a field on `User` in `classes4.dex`).
  - `f_client_ai`: `cur_ohr_last_result`, `cur_har_last_status`.
  - `f_performance` & `f_phone`: `net_connect_type`, `battery_temperature`, `screen_brightness`, `screen_brightness_auto_mode`, `stream_music_volume`, `mem_avail`, `cpu_usage`, `battery_pct`, `is_charge`, `weekday`, `hour`.

---

## 4. On-Device Model Census & ML Runtime Inventory

### 4.1 Counting Rule
Count **distinct bundled ML model weight/parameter files shipped statically inside the XAPK** across all 280 split APKs (all 762 `assets/` entries plus non-`lib/` entries), deduplicated by **SHA-256**. Exclude non-ML binary/config assets with explicit reasons. Dynamically downloaded models (Pitaya/CDN/Gecko) are **not** included in the static model count and are reported separately as runtime infrastructure + unknowns.

### 4.2 Static Bundled Model Count: **13 distinct ML model files** (13 unique SHA-256s)

- **`.tflite`:** `0`
- **`.onnx`:** `0`
- **`.param`:** `0`
- **`.bin` (ML):** `0`
- **`.model` (ByteDance):** **2**
- **`.rtttl` (Microblink BlinkCard OCR):** **11**

| # | Split APK | Asset Path | Size (bytes) | SHA-256 | Classification |
|---:|---|---|---:|---|---|
| 1 | `com.zhiliaoapp.musically.apk` | `assets/model/ttfacemodel/tt_face_v11.1.model` | 888,558 | `c4b081d04f6829f7cd5849abca0941891f1a7f2cb250efd7f0e42fece5426610` | ByteDance face detection/landmark model (`tt_fsnew_v2.1`) |
| 2 | `com.zhiliaoapp.musically.apk` | `assets/model/ttfaceattrmodel/tt_face_attribute_age_v2.0.model` | 158,986 | `d216c4bdc93239e418d83b734d617380dc8cf8db744f38e158f6f4e41cfbdca2` | ByteDance face attribute/age model |
| 3 | `df_ccdc_impl_ocr.apk` | `assets/microblink/blinkcard/Model_ee471cb6e7...9a7ca.rtttl` | 2,245,025 | `74174713ad1974152b8a5d92405b91bf84ee515a36f5691f7314a6b4720f352c` | Microblink BlinkCard credit-card OCR model |
| 4 | `df_ccdc_impl_ocr.apk` | `assets/microblink/blinkcard/Model_e946dc0b1d...2eab6.rtttl` | 1,028,079 | `5b531081f2d15eda91f1598089281c4a887a4990325eac3f66ffbf23de359e8f` | Microblink BlinkCard OCR model |
| 5 | `df_ccdc_impl_ocr.apk` | `assets/microblink/blinkcard/Model_f132d1bd76...5601c6.rtttl` | 834,809 | `00caf18a73114c05903ddb448afbd1191ff07825a318664fcc82360ce7e9290d` | Microblink BlinkCard OCR model |
| 6 | `df_ccdc_impl_ocr.apk` | `assets/microblink/blinkcard/Model_47a2b4fe35...23d43.rtttl` | 336,957 | `f088377e3391855d5ada5ff4001c89fdb6acd29a40f25b346bc988c6e84f4f50` | Microblink BlinkCard OCR model |
| 7 | `df_ccdc_impl_ocr.apk` | `assets/microblink/blinkcard/Model_3b11c3ffac...d89c2.rtttl` | 268,709 | `baae6d2360a3ce299b13b0750f6f8f21d4eb9961031b1cb6318bb59c29ca2d65` | Microblink BlinkCard OCR model |
| 8 | `df_ccdc_impl_ocr.apk` | `assets/microblink/blinkcard/Model_b9263312a9...44583.rtttl` | 268,261 | `8cd96554162a2b0b7d413d95b3d99da6cfd8e84caa499714f034850f788cbcd7` | Microblink BlinkCard OCR model |
| 9 | `df_ccdc_impl_ocr.apk` | `assets/microblink/blinkcard/Model_830c13896f...839699.rtttl` | 257,023 | `ee18e0f7a9b964eb2fb4dd08abe6f5017f0ae9486f308c9a27d65e81dcc85aa8` | Microblink BlinkCard OCR model |
| 10 | `df_ccdc_impl_ocr.apk` | `assets/microblink/blinkcard/Model_9f6734be0f...4ee85.rtttl` | 83,628 | `c0d8dca352eef82edbfcb63465f656783e5cdda57b435104c25b1a552ddd6263` | Microblink BlinkCard OCR model |
| 11 | `df_ccdc_impl_ocr.apk` | `assets/microblink/blinkcard/Model_349432d66e...740f3.rtttl` | 48,315 | `70c2d6e2db5739948f6b25c691454328e64fee3de381b19d4f984d238f201e2c` | Microblink BlinkCard OCR model |
| 12 | `df_ccdc_impl_ocr.apk` | `assets/microblink/blinkcard/Model_1118d9d674...05305.rtttl` | 19,100 | `5175cfccf687db041900edf58775cdda68553977e043941166fc63d26d460298` | Microblink BlinkCard OCR model |
| 13 | `df_ccdc_impl_ocr.apk` | `assets/microblink/blinkcard/Model_cc1fab8df4...8e33e9.rtttl` | 3,733 | `61e33f9748bd27c4e2bb88fc677e05a8517b018fbc3d9899b6e9e852a627dcc0` | Microblink BlinkCard OCR model |

### 4.3 Excluded Non-ML Blobs (with Reasons)
- `DebugProbesKt.bin` (1,738 B, base APK): Kotlin coroutines debug probe metadata, not ML weights.
- `assets/ep_plugin_mock.epmock` (2,621,440 B, `df_camera_biz.apk`): Effect-platform mock plugin placeholder blob (unknown format, excluded from verified ML count; noted in Unknowns).
- `assets/nxstring/*.xrsc` (99 files across base & locale splits, header `NxString`): Compiled localized string tables.
- `assets/*.zip` (7 files in base APK: `ttmg-core.js.zip`, `ttlive_smooth_local.zip`, `duet_default_layout.zip`, `smooth.zip`, `reshape.zip`, `jsb_whitelist.zip`, `ttlive_composer.zip`): Verified ZIP entries are JS scripts, Lua scripts, 3D meshes, GLSL/xshader assets, and JSON configs—no model weight files.
- `assets/nd` (5,424 B, ELF binary), `assets/na.czl` (2,094 B), `assets/ph_raw`, `assets/ph_index`, `assets/builtin_network_config`, `assets/s-appsflyer/{a-,b-,c-,d-}` (Java serialized blobs), `assets/strategy/smart_lock.json` (113 B fallback rule JSON), 486 JSON files (Lottie/config/manifest), fonts (`.ttf`/`.otf`), images (`.png`), and `META-INF/*.version` files: non-ML assets.

### 4.4 On-Device ML Runtimes & OTA Delivery Infrastructure
Although only **13** model files are statically bundled, the binary ships a substantial **over-the-air (OTA) on-device ML runtime stack**:
- **ByteNN:** `libbytenn.so` (3.13 MB), `libbytennwrapper.so` (51 KB), `libbytennllm.so` (1.67 MB), `libbytennllm-jni.so` (150 KB), `libByteAINN.so` (51 KB); referenced in **24 arm64 `.so` libs** (48 across both ABIs), **15 top-level DEX**, and **3 packed DEX**.
- **Pitaya / Client-AI / Embedded Python Stack (`df_pitaya.config.arm64_v8a.apk`):** `libAndroidPitayaCore.so` (6.23 MB), `libpythonA.so` (2.18 MB), `libBDPythonVM.so` (451 KB), `libBDMicroPythonVM.so` (494 KB), `libpy-cv-numpycv.so` (5.12 MB), `libpy-numpy.so` (1.80 MB), `libfast_engine.so` (2.05 MB), `libTTNativeML.so` (199 KB), `libByteAIDT.so` (35 KB, decision trees), `libCepProxy.so` / `libCepFast.so` (complex event processing), plus `libcybertron_base.so` (428 KB) and `libstarship_sdk.so` (1.05 MB) in `config.arm64_v8a.apk`.
- **TFLite / Gemini Nano hooks:** `TFLiteNativeTask.queryPitayaModelPath` (`libdex_df_ship.so!classes.dex`), `IGeminiNanoSpi` / `GeminiNanoExecution` (`com.google.android.apps.aicore.service.BIND_SERVICE` permission).
- **Hardcoded OTA ML Package URLs (2 found in DEX):**
  - `https://sf16-va.tiktokcdn.com/obj/ml-obj/loadmore_540_v3.zip` (`classes5.dex::SmartFeedLoadMoreServiceImpl`)
  - `https://sf16-va.tiktokcdn.com/obj/ml-obj/global_10s_con_v3_70.zip?9205e03105620a400f1f0cfd6154f108` (`classes5.dex::SmartFeedPreloadServiceImpl`)
- **DEX ML/ClientAI/Pitaya/HAR/OHR Class Census:** `811` classes total across all 90 DEX files, including `111` top-level `Smart*` / `*ServiceImpl` / `ml/impl/*` classes (e.g., `SmartHARServiceImpl`, `SmartOHRServiceImpl`, `SmartIdleDetectionServiceImpl`, `SmartPlaytimePredictServiceImpl`, `SmartFeedLoadMoreServiceImpl`, `SmartFeedPreloadServiceImpl`, `SmartFeedAdUIServiceImpl`, `SmartCDNRankServiceImpl`, `SmartPreloadCommentV2ServiceImpl`, `SmartPreloadProfileV2ServiceImpl`, `WeakNetworkPortraitServiceImpl`, `KairosNextOpenPredictConfig`, `ClientAITranslationServiceImpl`, `VibeClientAIServiceImpl`, `LiveClientAIServiceImpl`, `SmartClassifyServiceImpl`, `SmartMLSceneServiceImpl`). The specific counts `"25+ on-device AI models"` and `"52 silent engines"` cannot be confirmed from static bundled files because OTA Pitaya packages are server-delivered.

---

## 5. Sensor, Telemetry & Manifest Permission Surface

### 5.1 Static String Surface Across All 90 DEX Files (62 top-level + 28 packed)

| Surface | Key Identifiers Found | DEX File Count / Raw Hits | Notes |
|---|---|---:|---|
| **Motion / Sensors** | `SensorManager`, `registerListener`, `getDefaultSensor`, `accelerometer`, `gyroscope`, `TYPE_LIGHT`, `HARService.getLastSensorMeanValueArray` | `SensorManager` (25/49), `registerListener` (21/61), `accelerometer` (13/32), `gyroscope` (9/41), `TYPE_LIGHT` (2/2) | `TYPE_ACCELEROMETER`/`TYPE_GYROSCOPE` constant names are inlined as integer literals (`1`/`4`) by Java/Kotlin compilers (`0` string hits), while string names and `SensorManager` APIs are present. Standard Android motion sensors require no manifest permission. |
| **Battery / Charging** | `BatteryManager`, `battery_pct`, `battery_temperature`, `is_charge`, `low_power_mode` | `BatteryManager` (11/17), `battery_pct` (9/10), `battery_temperature` (11/13), `is_charge` (8/9) | Present in `LX/06Xe` (`device_info`), `PerformanceParamsWithRequestConfig`, and `libcybertron_base.so` (`f_phone`, `f_performance`). |
| **Brightness / Ambient Light** | `screen_brightness`, `SCREEN_BRIGHTNESS`, `env_light`, `screen_auto_mode` | `screen_brightness` (15/28), `env_light` (3/3) | Present in `LX/06RR` (`device_info.brightness`) and `libcybertron_base.so` (`f_performance`). |
| **Audio / Mute / Volume** | `AudioManager`, `getStreamVolume`, `getRingerMode`, `isStreamMute`, `stream_music_volume` | `AudioManager` (36/124), `getStreamVolume` (21/21), `getRingerMode` (4/4), `isStreamMute` (1/1), `stream_music_volume` (2/3) | Present in `LX/06Xe` (`device_info.stream_music_volume`), `LX/064L` (`volume`, `sound_output_device`), and `libcybertron_base.so`. |
| **Typing / Keystroke** | `TextWatcher`, `onTextChanged`, `beforeTextChanged`, `afterTextChanged`, `input_text`, `raw_keyword`, `auto_keystrokes_code_detected` | `TextWatcher` (46/93), `onTextChanged` (45/205), `input_text` (14/23), `raw_keyword` (1/1), `keystroke` (1/1) | `TextWatcher` is standard Android UI boilerplate; `raw_keyword` is a parameter on `TypingRecommendationApi.getTypingRecommendation` (`im/typing_recommendation`). `unsent` (3/7) hits IM retry DAO (`IMMsgDao getUnSendMessagesByConversation`), not a feed keylogger. |
| **Clipboard** | `ClipboardManager`, `getPrimaryClip` | `ClipboardManager` (17/30), `getPrimaryClip` (3/5) | Present in `classes.dex`, `classes3.dex`, `df_a_dex::classes21.dex`. Call-site trigger conditions not traced statically (`UNKNOWN`). |
| **Wi-Fi SSID / BSSID** | `WifiManager`, `WifiInfo`, `getConnectionInfo`, `getSSID`, `getBSSID` | `WifiManager` (9/22), `WifiInfo` (7/19), `getConnectionInfo` (4/4), `getSSID` (6/12), `getBSSID` (2/2) | `android.net.wifi.WifiInfo.getBSSID` present in `classes3.dex` and `classes4.dex`; `wifi_ssid`/`wifi_bssid` keys: `0` hits. |

### 5.2 Extracted `AndroidManifest.xml` Permissions
- **Base APK (`com.zhiliaoapp.musically.apk`):** **64 permissions** extracted via AXML parsing. Notable sensor/network/device/AI permissions:
  - Location & Local Network: `ACCESS_FINE_LOCATION`, `ACCESS_COARSE_LOCATION`, `ACCESS_MEDIA_LOCATION`, `ACCESS_WIFI_STATE`, `CHANGE_WIFI_STATE`, `ACCESS_LOCAL_NETWORK`, `BLUETOOTH`, `BLUETOOTH_SCAN`, `BLUETOOTH_CONNECT`, `BLUETOOTH_ADVERTISE`, `NFC`
  - Media & Screen: `CAMERA`, `RECORD_AUDIO`, `MODIFY_AUDIO_SETTINGS`, `DETECT_SCREEN_CAPTURE`, `DETECT_SCREEN_RECORDING`, `FOREGROUND_SERVICE_CAMERA`, `FOREGROUND_SERVICE_MICROPHONE`, `FOREGROUND_SERVICE_MEDIA_PROJECTION`, `FOREGROUND_SERVICE_MEDIA_PLAYBACK`
  - Contacts / Storage / System: `READ_CONTACTS`, `READ_MEDIA_IMAGES`, `READ_MEDIA_VIDEO`, `READ_MEDIA_AUDIO`, `READ_EXTERNAL_STORAGE`, `WRITE_EXTERNAL_STORAGE`, `SYSTEM_ALERT_WINDOW`, `USE_BIOMETRIC`, `USE_FINGERPRINT`, `WAKE_LOCK`, `POST_NOTIFICATIONS`
  - AI / Ads / Vendor: `com.google.android.apps.aicore.service.BIND_SERVICE`, `ACCESS_ADSERVICES_AD_ID`, `ACCESS_ADSERVICES_ATTRIBUTION`, `com.google.android.gms.permission.AD_ID`, `com.samsung.android.mapsagent.permission.READ_APP_INFO`, `com.oplus.ocs.permission.third`
  - Hardware features (13, all `required=0`): includes `android.hardware.npu`, `android.hardware.camera`, `android.hardware.microphone`, `android.hardware.location.gps`, `android.hardware.wifi`.
  - **Absent:** `ACTIVITY_RECOGNITION` and `HIGH_SAMPLING_RATE_SENSORS` are **not** declared.
- **Extra permissions in non-base splits:** `android.permission.BIND_WALLPAPER` (`df_wallpaper_main.apk`), `android.permission.INSTALL_PACKAGES` (`df_ship.apk`), `android.permission.FLASHLIGHT` (`df_ccdc_impl_ocr.apk`).

---

## 6. Per-Claim Verdict Table

*Verdict taxonomy: `VERIFIED-IN-BYTES`, `PRESENT-AS-STRING-ONLY`, `NOT-FOUND`, `SERVER-SIDE-UNKNOWABLE`. String or schema presence in shipped bytes does **not** prove runtime activation, experiment enrollment, or server-side ranking influence (all marked `UNKNOWN` / `SERVER-SIDE-UNKNOWABLE`).*

| Source | Claim | Verdict | Byte-Level Evidence & Scope Caveats |
|---|---|---|---|
| `@ayoships` | `real_time_client_info_v2.device_info.har_predict` `{static_percent, walking_percent, lie_down_percent, by_car_percent}` | **VERIFIED-IN-BYTES** (schema); **SERVER-SIDE-UNKNOWABLE** (ranking use) | Exact Wire Protobuf hierarchy in `com.zhiliaoapp.musically.apk::classes4.dex`: `LX/064L.real_time_client_info_v2: LX/06j2` → `device_info: LX/06Xe` → `har_predict: LX/06TX` with exact `Double` fields `static_percent`, `walking_percent`, `lie_down_percent`, `by_car_percent`; gated by `PerformanceParamsWithRequestConfig.enable_har_predict`; backed by `SmartHARServiceImpl`. Runtime firing/AB flag state: **UNKNOWN**. |
| `@ayoships` | `play_time_predict` | **VERIFIED-IN-BYTES** (schema & service) | `LX/06Xe.play_time_predict: LX/06t1` (`task0_gt2s`, `task1_gt8s`, `task2_gt12s`), `enable_play_time_predict`, `FeedPagingDurationConfig` (`fast_play_time_predict`, `slow_play_time_predict`), `SmartPlaytimePredictServiceImpl` (`classes6.dex`), `libpreload.so` (`vod_playtime_prediction`). Runtime firing/ranking impact: **UNKNOWN**. |
| `@ayoships` | Battery / charging / brightness / mute + ~50 variables per For You batch | **VERIFIED-IN-BYTES** (schema fields); **UNKNOWN** (exact per-batch active count) | `LX/064L` has 211 request fields; `LX/06Xe` (`device_info`) has 29 data fields including `battery_pct`, `battery_temperature`, `is_charge`, `low_power_mode`, `brightness` (`env_light`, `screen_auto_mode`, `screen_brightness`), `stream_music_volume` (plus `volume`, `sound_output_device` on `LX/064L`). No boolean field literally named `mute` in `LX/06Xe` (`isStreamMute` appears in `df_a_dex::classes4.dex`). Exact active variables sent per batch at runtime: **UNKNOWN**. |
| `@ayoships` | 25+ on-device AI models | **NOT-FOUND** (in static bundled assets: **13** found); **UNKNOWN** (including OTA Pitaya models) | Static census finds **13** distinct bundled ML model files (2 ByteDance face `.model` + 11 Microblink BlinkCard `.rtttl` OCR). However, Pitaya/ByteNN/Python OTA runtime (`libAndroidPitayaCore.so`, `libbytenn.so`, `libbytennllm.so`) + 2 hardcoded CDN URLs (`loadmore_540_v3.zip`, `global_10s_con_v3_70.zip`) prove models are downloaded dynamically; total OTA model count is **UNKNOWN**. |
| `@ayoships` | Unsent typed text collected (`raw_keyword`) | **VERIFIED-IN-BYTES** (IM typing-recommendation API param); **UNKNOWN** (retention / non-IM scope) | `df_a_dex.apk::classes6.dex`: `TypingRecommendationApi.getTypingRecommendation` (`im/typing_recommendation`) takes `@Query`/`@Field` parameter `raw_keyword` alongside `to_userid`, `chat_type`, `sticker_ab_json`. No evidence of general unsent-draft harvesting outside IM typing recommendation; server-side storage/use is **SERVER-SIDE-UNKNOWABLE**. |
| `@ayoships` | Skip-prediction emergency batch | **VERIFIED-IN-BYTES** (smart load-more skip/remainder trigger); **NOT-FOUND** (literal "emergency batch" label) | `SmartFeedLoadMoreServiceImpl` (`classes5.dex`) uses `feed_load_more_ml` (`loadmore_540_v3.zip`), `left_videos_cnt`, `skipTimes`, `skipCount`, `lp_predict`, `needCheckLoadMore`. Literal terms `skip_predict` and `urgent_batch` were **NOT-FOUND**; runtime trigger behavior: **UNKNOWN**. |
| `@ayoships` | Lost-focus live push (`lost_focus` / `live_pull`) | **VERIFIED-IN-BYTES** (component & flag strings); **UNKNOWN** (end-to-end trigger wiring) | `InnerPushAIExp$AIConfig` (`classes7.dex`) contains `enable_pitaya_lost_focus`; `df_a_dex::classes24.dex` contains `LiveLostFocusComponent` & `LX/1NlQ.onPageSelected` (`lost_focus`, `lostfocus`); `live_pull` / `live_push` exist across DEX and `libpreload.so`. Whether `lost_focus` triggers a live push at runtime: **UNKNOWN**. |
| `@ayoships` | Dozed-off detection | **VERIFIED-IN-BYTES** (drowsy/idle/sleep state logic); **NOT-FOUND** (literal `dozed`/`doze_off`) | `SmartIdleDetectionServiceImpl` & `SmartIdleDetectionConfig` (`classes6.dex`) implement `enhance_drowsy`, `enhance_awake`, `enhance_drowsy_confirm_count`, combining `last_down_timestamp` with `cur_har_last_status` and phone attitude (`cur_har_last_screen_up_down_att`, `top_down_att`, `left_right_att`); `LX/0AV2` logs `ml_idle_detection_tick` with `har_status` and `sleep_state`. Literal `doze_off`/`dozed`: **NOT-FOUND**. Runtime firing: **UNKNOWN**. |
| `@ayoships` | Next-open prediction | **VERIFIED-IN-BYTES** (service & config identifiers) | `com.zhiliaoapp.musically.apk::classes4/5/6/9/14.dex` contain `KairosNextOpenPredictConfig`, `app_next_open_predict`, `kairos_next_open_prediction_v1`, `kairos_casper_next_open_predict`, `ml_kairos_next_open_accuracy`, `prediction_minutes`, `app_start_predict_list`, `app_daily_first_start_predict_list`. Runtime activation: **UNKNOWN**. |
| `@ethanjlim` | `ActivityPrediction` with same HAR fields | **NOT-FOUND** (class name `ActivityPrediction`); **VERIFIED-IN-BYTES** (HAR fields under obfuscated Wire class `LX/06TX;`) | Literal `ActivityPrediction` = `0` hits across all 90 DEX and 598 `.so` libs. The 4 HAR fields (`static_percent`, `walking_percent`, `lie_down_percent`, `by_car_percent`) exist in obfuscated Wire protobuf class `LX/06TX;`; original proto message name is **UNKNOWN**. |
| `@ethanjlim` | `HandednessPrediction` | **NOT-FOUND** (class name `HandednessPrediction` / `handedness`); **VERIFIED-IN-BYTES** (equivalent `ohr_predict` / `SmartOHRServiceImpl`) | Literal `HandednessPrediction` and `handedness` = `0` hits across all 90 DEX and 598 `.so` libs. Equivalent handedness prediction exists under `ohr_predict: LX/06T6` (`hand`, `confidence`, `left_percent`, `right_percent`), `SmartOHRServiceImpl`, and `OHRPitayaEngine`. |
| `@ethanjlim` | 52 silent engines | **NOT-FOUND** (literal count `52`); **UNKNOWN** (total runtime engine count) | Static DEX census finds 811 ML/ClientAI/Pitaya/HAR/OHR classes and 111 top-level `Smart*`/service-impl classes, plus dynamic Pitaya execution. No static registry enumerating exactly `52` engines was found; dynamic server-configured Pitaya packages are **UNKNOWN**. |
| `@ethanjlim` | `enhance_drowsy` logic | **VERIFIED-IN-BYTES** | `SmartIdleDetectionServiceImpl` & `SmartIdleDetectionConfig` (`classes6.dex`): `enhance_drowsy`, `enhance_awake`, `enhance_drowsy_confirm_count`, `enhance_enabled`, `enhance_range_vote`, `enhance_weak_extra_gap_seconds`, consuming `cur_har_last_status`, attitude features, and `last_down_timestamp`. Runtime activation/effects: **UNKNOWN**. |
| `@ethanjlim` | `rec_skip` / `rec_like` / `rec_follow` (and `rec_finish`) pre-scores | **VERIFIED-IN-BYTES** (client feature keys & cache columns); **SERVER-SIDE-UNKNOWABLE** (origin/ranking formula) | Present in `libcybertron_base.so` (`f_recommend_score`: `rec_staytime`, `rec_skip`, `rec_finish`, `rec_click_comment_model_score`, `rec_comment`, `rec_like_model_score`, `rec_dislike`, `rec_follow`, `rec_head`, `rec_cover`), `df_a_dex::classes24.dex::LX/1MUj;`, `classes4.dex::MLDataCenterServiceImpl;`, and SQLite table `cold_cache_mode_feed_pb` (`rec_finish` column). |
| `@ethanjlim` | `predicted_age_group` | **VERIFIED-IN-BYTES** (client portrait & User model fields); **SERVER-SIDE-UNKNOWABLE** (classifier training/use) | `predicted_age_group` present in `User` JSON adapter (`classes4.dex`, `classes3.dex`, `classes13.dex`); `m_predicted_age_group_classifier_latest` & `predicted_age_group_classifier_latest` in `AudioUserPortraitServiceFactory.getUserAgeGroup` (`df_a_dex::classes29.dex`) and `libcybertron_base.so` (`f_solaria_portrait`). Also note bundled `tt_face_attribute_age_v2.0.model` in base APK. |

---

## 7. Unknowns List (Unsmoothed)

1. **Runtime Activation & Experiment Gating:** Static presence of `har_predict`, `ohr_predict`, `play_time_predict`, `enhance_drowsy`, `enable_pitaya_lost_focus`, `kairos_next_open_prediction_v1`, and `raw_keyword` does not establish whether Libra/AB flags enable them for any given user, region, or device.
2. **Server-Side Consumption & Ranking Impact:** Whether server-side For You ranking, ad targeting, or notifications actually consume `lie_down_percent`, `ohr_predict`, `battery_pct`, `brightness`, `raw_keyword`, or `predicted_age_group` is **SERVER-SIDE-UNKNOWABLE** from static binary inspection.
3. **Dynamic OTA Pitaya / Gecko Model Catalog:** Because TikTok ships Pitaya + Python/NumPy/OpenCV + ByteNN + TFLite/ByteAIDT loaders that fetch models over the air (`tiktokcdn.com/obj/ml-obj/...`, `PitayaResourceSpi`, `client_ai_fetch_pkg_config`), the true count, architectures, inputs, and weights of models executed on a live device are **UNKNOWN**.
4. **Opaque Non-ELF `.so` Binaries:** 12 `.so` files (6 per ABI) are non-ELF/non-ZIP: `liblynxsuit.so`, `liblynxsuit2.so`, `liblynxsuit3.so`, `liblynxsuit4.so`, `libmedia.so` (`\x7fKOM` magic) and `libnterp_blacklist.so` (`NBL1` magic). Their decoded contents were not inspected.
5. **Unclassified Asset `ep_plugin_mock.epmock`:** `df_camera_biz.apk::assets/ep_plugin_mock.epmock` (2,621,440 bytes) has unrecognized binary header; excluded from the verified 13-model count, actual internal contents **UNKNOWN**.
6. **Obfuscated Proto Message Names:** R8/ProGuard obfuscated Wire proto class names (`LX/064L;`, `LX/06j2;`, `LX/06Xe;`, `LX/06TX;`, `LX/06T6;`, `LX/06t1;`); whether `LX/06TX;` was originally named `ActivityPrediction` or `HarPredict` in `.proto` source is **UNKNOWN**.
7. **APK Signature Cryptographic Verification:** `keytool`/`jarsigner`/`apksigner` are absent; X.509 cert metadata was parsed from `META-INF/BNDLTOOL.RSA` via `openssl`, but full v1/v2/v3 cryptographic integrity verification was not run (**UNKNOWN**).
8. **Trigger Conditions for Clipboard, Wi-Fi BSSID, and `raw_keyword`:** Static string/method presence proves API linkage (`getPrimaryClip`, `WifiInfo.getBSSID`, `im/typing_recommendation` with `raw_keyword`), not invocation frequency, user-consent gating, or whether `raw_keyword` is debounced or fires on every character typed (**UNKNOWN**).
9. **Mapping to Exact Claimed Counts (`25+` models, `52` engines, `50` per-batch variables):** Static analysis cannot verify those exact headline numbers without observing live network payloads and live Pitaya package downloads (**UNKNOWN**).
