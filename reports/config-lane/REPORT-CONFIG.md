# Experiment / config-gates lane — TikTok Android v47.9.3

Pin verified: `tiktok-47-9-3.xapk` sha256 `36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48` (matches brief). Static only; nothing executed/installed/uploaded. Method: streaming zip reads of base + `df_a_dex` + `df_pitaya*` + `df_ship*` + `config.arm64_v8a` splits; dex/native/asset string census (`scan.py`, raw output `scan-out.txt`, structured `hits.json`). Other lanes' reports not read; model census not redone.

## Server-pushed task/model infrastructure: Pitaya is real and modular

1. `df_pitaya` is a dynamic-feature split in the XAPK (`df_pitaya.apk` stub 12,709 B; `df_pitaya.config.arm64_v8a.apk` 7,226,850 B; armeabi-v7a twin 6,628,864 B), with `assets/dynamic_feature_install/df_pitaya.json` in base.
2. Native payload: `libAndroidPitayaCore.so`, `libAndroidPitayaProxy.so`, `libPitayaBdComponent.so`, `libPitayaTTPPolicy.so`, `libdex_df_pitaya.so` (arm64 + armv7).
3. `pitaya` string occurrences: 9,494 across 93 scanned entries. This is a first-class on-device ML/task runtime delivered as an installable module, consistent with server-pushed task sets changing without a full app update. Which tasks are pushed to a given user is server-side: UNKNOWN from bytes.

## Gate keys found (dex string evidence)

### HAR / lie-down — experiment-gated by construction
- `Lcom/ss/android/ugc/aweme/ml/ab/SmartHARExperiment;` and inner `SmartHARExperiment$SmartHarModel;` (base `classes4.dex`). The `ml/ab` package placement is itself the tell: HAR ships behind an A/B experiment config object.
- Keys/strings: `enable_har_predict`, `har_predict`, `smart_har_ml`, `har_android`, `har_type`, log line `triggerSmartHarPredict enable:` (base `classes4.dex`); `triggerSmartHarPredict`, `timerTriggerSmartHarPredict start:` (`classes10.dex`); `SmartHARServiceImpl@63c6.checkAndInitHarService$background$1`, `triggerSmartHarPredict real in task and envReady:` (`classes5.dex`).
- Sensor access strings: `bpea-har_get_sensor_accelerometer`, `bpea-har_get_sensor_gyroscope`, `bpea-har_get_sensor_linear_acceleration` (`classes4.dex`) — the HAR service reads motion sensors through a `bpea-` prefixed gate/telemetry wrapper.
- State keys: `cur_har_last_status`, `cur_har_last_result`, `cur_har_last_left_right_att`, `cur_har_last_screen_up_down_att`, `cur_har_last_top_down_att`, `cur_har_last_support_status`; feed-context keys `har_status`, `skip_har_status`, `livesdk_har_status`. `lie_down` occurs once in scanned entries; `har_predict` twice.
- Verdict: gated (experiment object + `enable_har_predict` key). Default value for a regular user: UNKNOWN — dex constant defaults were not extracted in this lane, and server assignment overrides client defaults regardless. Sends vs could-send: `har_status` in feed/live contexts = could-send at minimum; actual per-request inclusion is not proven by strings alone.

### Drowsy / idle — config object with enabled flag + confirm count
- `Lcom/ss/android/ugc/aweme/ml/ab/SmartIdleDetectionConfig;` (`classes6.dex`), data-class string `SmartIdleDetectionConfig(enabled=`, field `enhanceDrowsyConfirmCount` / key `enhance_drowsy_confirm_count`, `getEnhanceDrowsyConfirmCount`, event/key `enhance_drowsy` (2 occurrences, 1 dex).
- Service: `SmartIdleDetectionServiceImpl` with `startPollingIfNeeded`, `subscribeAppLifecycle` (`classes6.dex`, `classes14.dex`).
- Verdict: gated by `enabled` in an `ml/ab` config; drowsy requires a confirm count (hysteresis), not a single sample. Default `enabled` and confirm-count value: UNKNOWN.

### Next-open (Kairos) — experiment config + tracking sample rate
- `Lcom/ss/android/ugc/aweme/ml/impl/kairos/KairosExperimentConfig;` with `KairosExperimentConfig(trackingSampleRate=` (`classes6.dex`); `KairosPredictionConfig(historyRetentionDays=`.
- Keys: `kairos_service_enable`, `kairos_service_config`, `kairos_next_open_predict_config`, `kairos_next_open_prediction_v1`, `app_next_open_predict`, task name `kairos_casper_next_open_predict`, plus `kairos_casper_bg_predict`, `kairos_casper_fg_truth`, `kairos_casper_session_history_v1`, `kairos_daily_first_prediction`, `kairos_daily_first_evaluation_v1`, `kairos_accuracy`, `kairos_foreground_history`, `kairos_prediction_batch`.
- Accuracy self-evaluation machinery present: `KairosAccuracySnapshot`, `KairosEvaluation`, `KairosDailyFirstAccuracyReporter`.
- Verdict: gated (`kairos_service_enable` + experiment config) with a tracking sample rate — label/accuracy upload is sampled, rate value UNKNOWN. `bg_predict`/`fg_truth` naming supports background-prediction vs foreground-truth evaluation; background app start purpose remains UNKNOWN.

### Live pull / lost focus
- `live_pull` 22 occurrences / 7 entries; key `live_pull_sdk_get_data_interval` (`classes10.dex`) — a tunable interval gate. `lost_focus` 2 occurrences / 2 entries. Other `live_pull` hits are UI pull-down strings (`top_live_pull_down_*`), not feed logic.
- Verdict: interval-gated SDK data pull present; lost-focus live-push behavior UNKNOWN from this lane's evidence.

### Typing
- `raw_keyword` 1 occurrence in scanned entries; `TypingTracker` 0 in scanned splits. `typing` 706 occurrences, overwhelmingly UI/IME noise. No typing experiment/gate key identified in this lane. Verdict: UNKNOWN; weakest gate evidence of the set.

### Generic experiment/sample infrastructure
- `experiment` 6,503 occurrences / 86 entries; `sample_rate` 499/66, `sampleRate` 633/59, `sampling_rate` 61/23, `ab_test` 61/21, `config_key` 21/14. Sampling and A/B assignment are pervasive, not feature-specific exceptions.

## Regular-user verdict table

| Feature | Gate evidence in bytes | Default-on for regular user | Sends / could-send |
|---|---|---|---|
| HAR lie-down/activity | `SmartHARExperiment`, `enable_har_predict` | UNKNOWN (gated; assignment server-side) | could-send (`har_status` keys); per-request send unproven here |
| Drowsy/idle | `SmartIdleDetectionConfig(enabled=`, `enhance_drowsy_confirm_count` | UNKNOWN | could-send; confirm-count hysteresis |
| Next-open (Kairos) | `kairos_service_enable`, `KairosExperimentConfig(trackingSampleRate=` | UNKNOWN | sampled tracking upload by design; rate UNKNOWN |
| Live pull | `live_pull_sdk_get_data_interval` | UNKNOWN | could-send |
| Typing/raw_keyword | single `raw_keyword` hit, no gate key found | UNKNOWN | UNKNOWN |
| Pitaya task runtime | dynamic-feature split + native core/policy libs | module presence verified; pushed task set UNKNOWN | server-pushed by design |

## Unknowns (unsmoothed)
1. Every default value: `enable_har_predict`, idle `enabled`, `enhance_drowsy_confirm_count`, `trackingSampleRate`, `live_pull_sdk_get_data_interval` — present as keys/fields, values not extracted (dex constants / server config).
2. Whether any gate is on for a default regular user, and per-region/per-account assignment.
3. Kill switches: no user-facing kill-switch string identified for HAR/Kairos/idle in scanned splits; absence here is not proof of absence in unscanned splits (language/density/dynamic-feature splits outside the scan set).
4. Whether `har_status` rides every feed batch or only specific surfaces (`skip_`, `livesdk_` prefixes suggest multiple consumers).
5. Pitaya pushed-task inventory for any given user; server-side only.
