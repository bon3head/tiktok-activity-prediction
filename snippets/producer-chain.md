# How lie_down_percent is produced

Traced call chain, Android 47.9.3:

1. Raw sensors: `bpea-har_get_sensor_accelerometer`,
   `bpea-har_get_sensor_gyroscope`, `bpea-har_get_sensor_linear_acceleration`
   via Android `SensorManager`. No `ACTIVITY_RECOGNITION` permission in
   the manifest, so no permission prompt exists to refuse.
2. `SmartHARServiceImpl` -> `HARService` (`LX/06Sf;`),
   `HARService.getLastSensorMeanValueArray`, log string `sensor.enable:`.
3. Model: `SmartHARExperiment$SmartHarModel` -> PitayaML scene
   `har_service_android`, downloaded at runtime. No HAR model file ships
   in the binary. Config keys: `smart_har_ml`, `har_android`, `har-service`.
4. Result cached as `cur_har_last_result` under `f_client_ai`, populated
   into `LX/06Xe.har_predict` by `LX/065h;->LIZJ`.
5. Sent (could-send, gated) in the feed request via `feed_carry` /
   `pitaya_info`. Gate: `enable_har_predict` on
   `PerformanceParamsWithRequestConfig`, plus `SmartHARService.enable()`,
   log string `triggerSmartHarPredict enable:`.
6. Not an OS API: zero callers of Google Play Services `DetectedActivity`
   in scanned dex.

Related machinery:

- Drowsy: `SmartIdleDetectionServiceImpl`, `enhance_drowsy`,
  `enhance_drowsy_confirm_count`, `enhance_awake` (classes6.dex).
  Confirmed effect: pauses prefetch and decoder pre-warm.
- Next-open: `kairos_casper_next_open_predict`, `kairos_service_enable`,
  `KairosExperimentConfig(trackingSampleRate=`, `bg_predict`/`fg_truth`
  self-grading pair, `keep_warm` lifecycle jobs.
- Lost focus: `lost_focus`, `enable_pitaya_lost_focus`.
- Typing: `raw_keyword` (1 string, 0 references), `TypingRecommendationItem`.
- Clipboard: `ClipboardManager`, `LocalClipboard`, `ClipboardLancet`.
- Wi-Fi: `WifiInfo.getBSSID/getMacAddress/getIpAddress`,
  `ScanResult.BSSID/SSID` reflection strings.
- Touch: `last_touch_x/y`, `timeout_in_seconds_when_no_touch`, `step_counter`.
