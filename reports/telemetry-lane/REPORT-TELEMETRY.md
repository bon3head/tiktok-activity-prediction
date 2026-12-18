# Telemetry-tracer lane: TikTok Android v47.9.3

Pin verified: sha256 36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48. Static only.
Coverage: 624 entries searched (46 dex, 578 native .so), 7,215,893 strings. Dex string tables parsed directly; .so printable-string runs. Census script census.py, raw hits census.json (capped 12 hits/term). Dex neighbors are alphabetical string-table order, NOT structural context.

## Headline hits (exact)
- lie_down_percent: base classes4.dex idx54532 (sole hit). walking_percent, static_percent, by_car_percent: present. har_predict + enable_har_predict: classes4.dex. real_time_client_info + real_time_client_info_v2: classes4.dex; feed_query_real_time_client_info: classes5.dex. play_time_predict + enable/fast variants: classes4.dex. enhance_drowsy + enhance_drowsy_confirm_count + enhance_awake: classes6.dex. ActivityPrediction: NOT FOUND as exact string in searched corpus.
- battery_percent/battery_level/is_charging (+latest_n_* change-rate variants): multiple dex. screen_brightness: classes.dex. is_mute/mute_status/audio_volume: present.
- Motion: SensorManager, GyroscopeChange/startGyroscope, AccelerometerChange, ASENSOR_TYPE_GYROSCOPE/ACCELEROMETER native strings, step_counter. Activity-recognition exact term: not in top hits (UNKNOWN).
- Typing: raw_keyword sole hit df_a_dex classes6.dex; TypingRecommendationItem; INPUT_TEXT_CHANGED; keystroke only as auto_keystrokes_code_detected (account event, likely OTP autofill detection, not feed). Unsent hits are IM message retry, not drafts-to-feed.
- Clipboard: ClipboardManager/LocalClipboard/ClipboardLancet present (purpose UNKNOWN from strings).
- Wi-Fi: WifiInfo.getBSSID/getMacAddress/getIpAddress, ScanResult.BSSID/SSID reflection strings classes3.dex (could-send; reflection access pattern).
- Touch/idle: last_touch_x/y, no_touch_point, timeout_in_seconds_when_no_touch. No exact doze timer string found.
- Next-open: kairos_next_open_predict_config, kairos_casper_next_open_predict, app_next_open_predict, keep_warm lifecycle jobs. This corroborates next-open prediction machinery (Kairos = push/lifecycle system by naming; destination UNKNOWN).
- lost_focus + enable_pitaya_lost_focus; rec_skip present; live_pull hits are live-stream pull, not lost-focus live push; emergency_batch: NOT FOUND.

## Regular-user collection table
| system | collects | fires for regular user | kill switch | destination |
|---|---|---|---|---|
| HAR har_predict (lie_down/walking/static/by_car) | activity-state percents | UNKNOWN (enable_har_predict gate exists; default UNKNOWN) | enable_har_predict (server config presumably) | could-send: real_time_client_info_v2 field naming; sending call site not proven in this lane |
| real_time_client_info_v2 | device_info bundle | UNKNOWN | feed_query_real_time_client_info config | could-send to feed query |
| battery/charging | percent, level, is_charging, change rate | UNKNOWN | UNKNOWN | could-send |
| brightness/mute | screen_brightness, is_mute, audio_volume | UNKNOWN | UNKNOWN | could-send |
| motion sensors | gyro/accel streams, step_counter | UNKNOWN (also camera/live uses) | UNKNOWN | could-send; local use proven only as API presence |
| typing | raw_keyword, typing recommendation | UNKNOWN | UNKNOWN | could-send; unsent-to-feed NOT proven |
| clipboard | clipboard access API | UNKNOWN | UNKNOWN | could-send |
| Wi-Fi | SSID/BSSID/MAC/IP reflection | UNKNOWN | UNKNOWN | could-send |
| drowsy | enhance_drowsy + confirm count | UNKNOWN | enhance_enabled | local behavior (autoplay) plausible, UNKNOWN |
| next-open (Kairos) | next-open prediction, keep_warm jobs | UNKNOWN | kairos config | local scheduling/push, UNKNOWN |
| lost_focus (Pitaya) | lost-focus signal | UNKNOWN | enable_pitaya_lost_focus | could-send / local feed logic UNKNOWN |

## Per-claim verdicts (@ayoships telemetry)
1. Lie-down detector fields exist: VERIFIED-IN-BYTES (exact strings, base classes4.dex).
2. Sent with every For You batch + battery/charging/brightness/mute + 50 vars: PRESENT-AS-STRING-ONLY for fields; per-batch sending and count 50: UNKNOWN in this lane.
3. Unsent typed text collected: raw_keyword PRESENT-AS-STRING-ONLY; unsent-draft-to-feed: NOT-FOUND/UNKNOWN.
4. Emergency batch on skip prediction: emergency_batch NOT-FOUND; rec_skip present (server score naming).
5. Lost-focus live push: lost_focus present; live-push linkage UNKNOWN.
6. Dozed-off detection: enhance_drowsy present; touch+lie-down mechanism UNKNOWN.
7. Next-open prediction + background start: kairos next_open_predict + keep_warm PRESENT-AS-STRING-ONLY, strongest corroboration after HAR.

Unknowns: gate defaults, sending call sites, destinations, regular-user firing, model vs heuristic for HAR, ActivityPrediction class name (absent as string; may be obfuscated), iOS parity.
