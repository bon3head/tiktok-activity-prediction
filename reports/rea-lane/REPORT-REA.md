# REA lane: TikTok Android v47.9.3 lie-down detector

Date: 2026-12-17/18. Independent REA-skills lane; Neon lane separate.

## Pin

1. Target `/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk`, sha256 `36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48`, 443,404,470 bytes. Re-verified before byte work: match.
2. YARA tier0 baseline: hit `telemetry_markers` (raw/yara-tier0.txt). Static only; nothing executed or uploaded.
3. Coverage (census.py, kept): 280 split APKs, 62 dex, 598 native libs, 660 entries, 978,970,284 bytes scanned for anchors (dex + .so + assets, ASCII; key anchors also UTF-16LE: 0 hits).

## Headline: lie-down detector is real, in the feed request proto

Field-name census (field_scan.py) + class reconstruction (class_fields.py), base split `com.zhiliaoapp.musically.apk`, `classes4.dex` (sha256 ecd4787e...661a7). Class names obfuscated, field names preserved for Wire protobuf serialization. Independent re-derivation: `strings -a` on classes4.dex returns all 8 anchors exact-match (raw/grep-rederive.txt).

```
LX/064L;  feed-request proto, ~190 fields, ADAPTER: com.squareup.wire.ProtoAdapter
  real_time_client_info_v2 : LX/06j2;
  real_time_client_info    : String        (v1)
  realtime_client_info_v3  : String
  batch_num, count, pull_type, session_id, gaid, idfa, openudid, ssaid,
  city_id/city_name, province_id, mcc_mnc, address_book_access,
  client_ai_download_json_str, disable_personalization, volume, ...
LX/06j2;  real_time_client_info_v2
  device_info      : LX/06Xe;
  consumption_data : LX/06aa;   (batch_num, day_view_time, play_num,
                                 consumption_items, un_consumed_list, ...)
  pitaya_info      : String
  publish_signal / query_info / search_signal / rec_sys_signals
LX/06Xe;  device_info (29 fields)
  har_predict       : LX/06TX;
  play_time_predict : LX/06t1;
  ohr_predict       : LX/06T6;
  battery_pct, battery_temperature, is_charge, low_power_mode,
  brightness: LX/06RR; {env_light, screen_auto_mode, screen_brightness}
  cpu_usage, gpu_usage, mem_avail, thermals_state, camera_status,
  dark_mode, data_save_mode, font_scale, keyboard_languages,
  net_connect_type, net_quality_level, screen_* (6), stream_music_volume
LX/06TX;  har_predict
  static_percent, walking_percent, lie_down_percent, by_car_percent : Double
LX/06t1;  play_time_predict
  task0_gt2s, task1_gt8s, task2_gt12s : Double
LX/06T6;  ohr_predict (handedness)
  hand: Integer, left_percent, right_percent, confidence : Double
```

Gates: `enable_har_predict` is a boolean field on `com.ss.android.ugc.aweme.experiment.consumption.PerformanceParamsWithRequestConfig` (classes4.dex); `enable_har_detect` also present (classes4.dex string table). So HAR collection is experiment/config-gated; default-on for a regular user is UNKNOWN from bytes alone.

No const-string xref loads `lie_down_percent` in classes4.dex (dex_xref.py, 0 xrefs): the name lives as a proto field name, populated via generated builder/adapter code, consistent with serialization rather than string-keyed JSON assembly.

## Other located systems

1. Drowsy/idle: `enhance_drowsy` + `enhance_awake` are const-string loaded in `Lcom/ss/android/ugc/aweme/ml/impl/idle/SmartIdleDetectionServiceImpl;->LIZIZ` (base classes6.dex, raw/xref-classes6.txt), with config fields `enhanceDrowsyConfirmCount`, `enhanceRangeVote`, `enhanceWeakExtraGapSeconds`. A confirm-count + vote + weak-gap design: a heuristic/state machine surface, not proof of a learned model.
2. Next-open: `KairosNextOpenPredictConfig` (classes14.dex), `kairos_casper_next_open_predict`, `kairos_next_open_prediction_v1`, `app_next_open_predict`, accuracy metric `ml_kairos_next_open_accuracy`; config strings xref'd in `LX/0S33;->invoke`.
3. Lost focus: `enable_pitaya_lost_focus` (classes7.dex), `lost_focus`/`lostfocus` (df_a_dex classes24.dex). Pitaya is the on-device ML task platform (below), so lost-focus is a Pitaya task gate. Live-video push as remedy: not found.
4. Recommend scores: `rec_skip`, `rec_finish`, `rec_like_model_score`, `rec_follow` strings present; `cold_cache_mode_feed_pb` SQLite table stores `rec_finish REAL` + `score REAL` per cached item (classes3.dex), i.e. server scores are cached client-side. `onPlayPrepare: rec_skip:` log string (classes4.dex). Pre-play server labeling itself is SERVER-SIDE-UNKNOWABLE from client bytes.
5. Age: `predicted_age_group`, `predicted_age_group_classifier_latest`, `m_predicted_age_group_classifier_latest`; bundled `tt_face_attribute_age_v2.0.model` + `tt_face_v11.1.model`.
6. Unsent text: `raw_keyword` present once (df_a_dex classes6.dex), 0 const-string xrefs in that dex. No evidence in this lane tying it to abandoned drafts or ranking.
7. Emergency batch: `emergency_batch` NOT-FOUND in 979MB scanned. Skip-prediction prefetch under another name remains possible.

## On-device ML platform + model census

Engines present (arm64): `libbytenn.so` 3.1MB, `libAndroidPitayaCore.so` 6.2MB, `libbytennllm.so`, `libstarship_sdk.so`, `libTTNativeML.so`, `libByteAINN.so`, `libcybertron_base.so` (holds rec_like/rec_follow strings). Dex: `Lcom/ss/bytenn/API;`, ByteNNConfig/Tensor, Pitaya API (PTYTaskConfig, PTYModelInfo, downloadPackage/queryPackage), StarshipModelPredict `onDeviceModelPredict`. Models are substantially runtime-downloaded packages (Pitaya downloadPackage, `client_ai_download_json_str` in feed request), so bundle census is a floor, not a total.

Counting rule: distinct bundled ML asset files by path+size, non-ML excluded, kept census script census.py.
Bundled count: 13 = 2 face `.model` (tt_face_v11.1 888,558B; tt_face_attribute_age_v2.0 158,986B) + 11 MicroBlink blinkcard `.rtttl` models (OCR split). Excluded: DebugProbesKt.bin, lifecycle .version files, NLETemplateModelJni libs (code, not weights).
Runtime-downloaded model count: UNKNOWN. "25+ on-device models" and "52 silent engines": UNVERIFIED, not refuted; the platform to run dozens of downloaded tasks demonstrably exists.

## Manifest / permissions

REA `inspect-android-package` unavailable: needs caller-supplied jadx-headless-mcp 0.7.1 JAR (`REA_JADX_MCP_JAR`), not on rack (raw/rea-inspect-package.json). REA `inspect-artifact` on base APK timed out at 120s under concurrent Neon RAM load (raw/rea-inspect-artifact.json). Fallback: AXML string-pool census (raw/manifest-permissions.txt): ACCESS_FINE/COARSE_LOCATION, ACCESS_WIFI_STATE, BLUETOOTH_SCAN/ADVERTISE/CONNECT, READ_CONTACTS, CAMERA, RECORD_AUDIO, AD_ID, ACCESS_LOCAL_NETWORK, DETECT_SCREEN_CAPTURE/RECORDING present. No ACTIVITY_RECOGNITION or BODY_SENSORS permission found; accelerometer/gyroscope need no Android permission, consistent with HAR from motion sensors.

UTF-16LE sweep (classes4/classes6 dex): 17/10 runs >=8 chars, all adjudicated phantom (symbol soup, hex tables); ASCII corpus complete for dex, no hidden UTF-16 anchors.

## Collection table (regular user, default settings)

| system | collects | fires for regular user | kill switch | destination |
|---|---|---|---|---|
| har_predict (LX/06TX) | static/walking/lie_down/by_car probabilities | UNKNOWN (enable_har_predict/detect gate, default unknown) | experiment config, no user switch found | collected-and-sent: field in feed-request proto |
| device_info (LX/06Xe) | battery, charging, brightness, env light, cpu/gpu/mem, thermals, volume, keyboard languages, net | UNKNOWN per-field gating | none found | collected-and-sent: same proto |
| play_time_predict | P(watch>2s/8s/12s) | UNKNOWN | enable_play_time_predict string present | collected-and-sent: same proto |
| ohr_predict | left/right hand percent + confidence | UNKNOWN | none found | collected-and-sent: same proto |
| SmartIdleDetection | drowsy/awake state, confirm count | UNKNOWN | enhance_enabled config | could-send: no sending call site traced in this lane |
| Kairos next-open | predicted next app open | UNKNOWN | kairos_service_enable string | could-send: accuracy metric implies reporting |
| raw_keyword | UNKNOWN semantics | UNKNOWN | UNKNOWN | could-send at most; 0 xrefs |
| predicted_age_group | age-group classifier output | UNKNOWN | UNKNOWN | could-send |

## Verdict table

| claim | verdict | evidence |
|---|---|---|
| lie_down/walking/static/by_car percent exist | VERIFIED | proto fields LX/06TX, classes4.dex, grep re-derived |
| har_predict inside real_time_client_info_v2.device_info | VERIFIED | LX/064L->06j2->06Xe->06TX chain, Wire ProtoAdapter |
| sent with feed batch requests | CORROBORATED | field sits in ~190-field feed-request proto with batch_num/pull_type; live traffic not captured |
| battery/charging/brightness/mute + 50 variables | VERIFIED in substance | device_info 29 fields incl. battery_pct/is_charge/brightness/stream_music_volume; whole request proto ~190 fields |
| play_time_predict | VERIFIED | LX/06t1 task0_gt2s/task1_gt8s/task2_gt12s |
| HandednessPrediction | VERIFIED as ohr_predict | left/right_percent + confidence; literal class name NOT-FOUND (obfuscated) |
| ActivityPrediction literal class | NOT-FOUND | obfuscated LX/06TX is the structure; name is creator's label |
| dozed-off detection | CORROBORATED | SmartIdleDetectionServiceImpl enhance_drowsy/awake code xrefs |
| next-open prediction | CORROBORATED | KairosNextOpenPredictConfig + accuracy metric |
| lost-focus | CORROBORATED | enable_pitaya_lost_focus gate; live-push remedy UNVERIFIED |
| emergency batch | NOT-FOUND | 0 hits, 979MB coverage |
| unsent typed text collected / affects feed | UNVERIFIED | raw_keyword string only, 0 xrefs |
| rec_skip/finish/like/follow pre-scores | CORROBORATED client-side | strings + cold-cache DB rec_finish/score columns; server computation UNKNOWABLE |
| predicted_age_group | CORROBORATED | classifier model names + bundled age model |
| 25+ on-device models / 52 engines | UNVERIFIED | 13 bundled ML assets; runtime-downloaded Pitaya/ByteNN tasks uncountable from bundle |

## Unknowns / limitations

1. Gate defaults (enable_har_predict etc.) and per-user/region enablement: server config, not in bytes.
2. Whether HAR probabilities come from a learned model, heuristic, or OS activity API: producer code not traced (obfuscated, no jadx provider); Google ActivityRecognitionResult type present in df_a_dex classes23.dex but linkage to har_predict unproven.
3. Server use of HAR/device_info in ranking: UNKNOWABLE from client.
4. Runtime model inventory: downloaded after install; bundle census is a floor.
5. REA android class/method decompile unavailable (jadx JAR absent); REA artifact inspect timed out. Findings rest on dex table parsing + grep re-derivation, not REA output alone.
6. iOS binary not examined; Android v47.9.3 only. Field names are protocol-level and cross-platform in structure, iOS counts/gating UNKNOWN.

Artifacts: census.py, dex_types.py, dex_xref.py, field_scan.py, class_fields.py; raw/census.json, raw/dex_types.json, raw/har-classes.txt, raw/sibling-protos.txt, raw/field-scan.txt, raw/xref-*.txt, raw/grep-rederive.txt, raw/manifest-permissions.txt, raw/yara-tier0.txt, raw/rea-inspect-*.json.
