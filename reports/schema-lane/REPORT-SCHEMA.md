# Schema Lane: Feed-Request Protobuf Reconstruction, TikTok Android v47.9.3

Pin verified: `tiktok-47-9-3.xapk` sha256 `36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48`. Static only; nothing executed, installed, or uploaded. Method: dex string-table parse (header string_ids) across all 44 dex files over 200 KB (15 in base `com.zhiliaoapp.musically.apk`, 29 in `df_a_dex.apk`; 18 stub dexes in feature splits under 3.5 KB not scanned), then field_id/class_def parsing to recover owning classes. Scripts kept: `scan.py`, `dexfields.py`; raw hits in `hits.json`, targeted dumps in `dexfields2.txt`/`targeted2.txt`.

Headline: the screenshot schema is real, verbatim, in this binary. It is Square Wire protobuf (`com.squareup.wire.Message` subclasses, obfuscated class names, unobfuscated field names), in base `classes4.dex`. The nesting matches the claim exactly:

```
LX/064L;  (feed request message, ~190 fields)
  pull_type: Integer
  real_time_client_info: String        (v1, string-encoded)
  real_time_client_info_v2: LX/06j2;
  realtime_client_info_v3: String
  realtime_client_info_ttm: Integer
  real_time_actions: String
  frequency_client_info: LX/06s3;
LX/06j2;  (real_time_client_info_v2)
  consumption_data: LX/06aa;
  device_info: LX/06Xe;
  pitaya_info: String
  publish_signal: LX/06tn;
  query_info: LX/06iz;
  rec_sys_signals: List
  search_signal: LX/06tg;
LX/06Xe;  (device_info)
  app_ads_detect_rsp: LX/06a0;  battery_pct: Double  battery_temperature: Double
  brightness: LX/06RR;  camera_status: Integer  cpu_usage: Double
  dark_mode: Integer  data_save_mode: Boolean  font_scale: Double
  gpu_usage: Double  har_predict: LX/06TX;  is_charge: Boolean  is_rtl: Boolean
  keyboard_languages: List  lite_mode: Boolean  low_power_mode: Boolean
  mem_avail: Double  net_connect_type: Integer  net_quality_level: Integer
  ohr_predict: LX/06T6;  play_time_predict: LX/06t1;
  screen_dip/dpi/height/resolution/width: String  screen_rating: Integer
  stream_music_volume: Double  thermals_state: Integer
LX/06TX;  (har_predict)
  by_car_percent: Double  lie_down_percent: Double
  static_percent: Double  walking_percent: Double
LX/06T6;  (ohr_predict, handedness)
  confidence: Double  hand: Integer  left_percent: Double  right_percent: Double
LX/06t1;  (play_time_predict)
  task0_gt2s: Double  task1_gt8s: Double  task2_gt12s: Double
LX/06RR;  (brightness)
  env_light: Double  screen_auto_mode: Integer  screen_brightness: Double
LX/06a0;  (app_ads_detect_rsp)
  detect_status_bitmap_part1/2: Long  install_status_bitmap_part1/2: Long  version: Integer
```

## Field sets in full

1. `real_time_client_info_v2` (`LX/06j2;`, classes4.dex): consumption_data, device_info, pitaya_info, publish_signal, query_info, rec_sys_signals, search_signal. Nested: consumption_data (`LX/06aa;`) = batch_num, batch_num_all, client_cache, consumption_items, day_view_time, general_context_timestamp, last_ad_timestamp, last_play_lives, last_session_unconsumptioned_items, last_show_lives, onboarding_signal_list, play_num, play_num_all, poi_num, refresh_trigger_signal, un_consumed_list. query_info (`LX/06iz;`) = avg_init_fetch_cost, avg_loadmore_cost, client_cache_detail. publish_signal/search_signal each = context_info + seq list. frequency_client_info (`LX/06s3;`) = outreach_frequency_info list.
2. `device_info` (`LX/06Xe;`): 29 fields listed above. Battery percent, charging (`is_charge`), brightness (nested, incl. ambient `env_light`), and volume (`stream_music_volume`) are all present, plus cpu/gpu usage, thermals, memory, network type/quality, camera status, keyboard languages, and an installed-app detection bitmap (`app_ads_detect_rsp`).
3. `har_predict` (`LX/06TX;`): exactly the four claimed percents, all Double, no other fields. `play_time_predict` is not a scalar: three threshold probabilities (watch >2s, >8s, >12s). `ohr_predict` is handedness (left/right percent + confidence + hand), corroborating the HandednessPrediction claim in structure.
4. Feed request (`LX/064L;`): ~190 fields including pull_type, batch_num/batch_number, count, offset, cursors, aweme_ids, cache_ids/consumed_cache_ids, interest_list(_v2), gaid/idfa/openudid/cdid/ssaid, device_id/iid, city/province/region, carrier/mcc_mnc, os_boot_time, volume, user_prompt, vod_behavior_string, real_time_actions. Full list in `dexfields2.txt` TARGETED section. The "50+ variables" claim is understated at schema level; whether all fields populate per request is UNKNOWN (Wire fields are optional; population is gated, see below).
5. Gating evidence: `PerformanceParamsWithRequestConfig` (classes4.dex) carries boolean switches `enable_har_predict`, `enable_play_time_predict`, `enable_battery_pct`-family flags (enable_cpu_usage, enable_gpu_usage, enable_is_charge, enable_low_power_mode, enable_mem_avail, enable_net_connect_type, enable_data_save_mode, enable_first_frame_duration, enable_block_count/duration). Schema presence does not prove the fields fire for a regular user; these switches say population is experiment/config controlled. Default values UNKNOWN from this lane.

## rec_* score fields

Not protobuf fields in any scanned dex. They are string keys, concentrated in `df_a_dex.apk!classes24.dex` string indices 50676-50688: rec_candidate_clip_id, rec_click_comment_model_score, rec_comment, rec_dislike, rec_finish, rec_finish_weight, rec_follow, rec_head, rec_like_model_score, rec_reason, rec_reason_tag, rec_share, rec_skip. Also rec_finish/rec_skip in base classes4.dex (60298/60302), rec_follow in classes5.dex, `onPlayPrepare: rec_skip:` log string in classes4.dex, and a Room table `cold_cache_mode_feed_pb` with a `rec_finish REAL` column (classes3.dex). Reading: score keys arrive with feed items (server-returned, cached locally, logged on play), consistent with server-computed recommend scores echoed in client logs/cache. No evidence in this lane that the client computes rec_* scores. Which exact container carries them on the wire (log_pb/extra JSON vs protobuf field under another name) is UNKNOWN.

## pull_type

`pull_type: Integer` is a field of the feed request message only (base classes4.dex); the string appears in 14 dexes as a JSON/query key. No enum type in the schema; value semantics are code constants, not strings. Recoverable values: literal `pull_type=0` string exists; no other numeric literals found. Named constants in string tables (PULL_DOWN_REFRESH, PULL_LOAD_MORE, PRE_PULL, MANUAL_REFRESH_PULL_DOWN) are UI/pull-refresh vocabulary, not proven pull_type values. Mapping of integers to refresh/load-more/emergency semantics: UNKNOWN from schema lane. The "emergency batch" claim gets no schema-level support or refutation here.

## Client-sent vs server-returned

1. Client-sent (request message `LX/064L;` and everything nested under real_time_client_info_v2): har_predict percents, play_time_predict, ohr_predict, device_info set, pull_type, consumption_data. These are fields the client serializes into the feed request. Whether the server uses them for ranking: SERVER-SIDE-UNKNOWABLE from the binary.
2. Server-returned: feed response message `LX/06aL;` (classes4.dex) with aweme_list, has_more, max/min_cursor, log_pb, extra, rec_playable_infos, server_predicted_time, enable_re_rank, status_code/msg. rec_* score keys pattern-match this side (item-attached, cached, logged), not the request side.
3. Direction caveat: Wire Message classes serve both encode and decode; direction is inferred from field semantics (request params vs aweme_list/status), not from a call-site trace. Confidence high for the two top messages, not byte-proven per field.

## Verdicts on @ayoships schema claims

1. `real_time_client_info_v2.device_info.har_predict {static, walking, lie_down, by_car}_percent`: VERIFIED-IN-BYTES, exact nesting and field names, base classes4.dex.
2. Battery/charging/brightness/mute + 50 variables per batch: schema VERIFIED (battery_pct, is_charge, brightness{env_light, screen_brightness, screen_auto_mode}, stream_music_volume; request message ~190 fields). Per-request population for regular users: UNKNOWN, config-gated (`enable_*` switches).
3. play_time_predict in device_info: VERIFIED-IN-BYTES; structure is three watch-duration threshold probabilities, not one score.
4. Recommend scores (skip/finish/like/comment/follow) labeled before playback: keys VERIFIED as strings (rec_skip, rec_finish, rec_like_model_score, rec_click_comment_model_score, rec_follow, rec_share, rec_dislike, rec_comment); server-computed reading CORROBORATED by cache/log placement; pre-play labeling timing UNKNOWN.
5. Emergency batch / lost-focus live push: NOT-FOUND at schema level (pull_type exists, values unmapped; no emergency/lost-focus field in the request schema). Not refuted; behavior could ride pull_type values or real_time_actions string.
6. Handedness prediction (Ethan): VERIFIED-IN-BYTES as ohr_predict in device_info.

## Unknowns

1. Protobuf field numbers/tags (Wire adapters hold them in code, not field tables; not extracted).
2. Which fields populate by default vs experiment; enable_* default values.
3. pull_type integer semantics.
4. rec_* wire container and exact score set per item.
5. real_time_client_info (v1) and realtime_client_info_v3 string payload schemas (string-encoded, not protobuf-typed here).
6. iOS parity: Android bytes only.
7. Whether server ranking consumes har_predict/play_time_predict at all.
