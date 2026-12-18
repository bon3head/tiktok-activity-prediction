# Server gates and model delivery

Every prediction feature sits behind a server-controlled experiment gate.
No user-facing toggle was found for HAR, Kairos, or idle detection.

Gate keys recovered:

```
enable_har_predict          enable_play_time_predict
enable_battery_pct          enable_cpu_usage
enable_gpu_usage            enable_is_charge
enable_low_power_mode       enable_mem_avail
enable_net_connect_type     enable_data_save_mode
kairos_service_enable       enable_pitaya_lost_focus
smart_har_ml                client_ai_idle_detection_config
```

Model delivery: Pitaya server-pushed tasks (`libAndroidPitayaCore.so`,
`/api/v4/pitaya/distribute`, feature-store schema, predict/label logging).
Engines in binary: ByteNN (`libbytenn.so`, CPU/OpenCL/DSP/NPU/APU),
ByteNN-LLM with LoRA/ViT, LiteRT/TFLite, `libTTNativeML`, `libByteAINN`.

Bundled models: 13 total. `tt_face_v11.1.model` (888,558 B),
`tt_face_attribute_age_v2.0.model` (158,986 B), 11 MicroBlink BlinkCard
OCR models under `.rtttl` ringtone extension.
140+ model paths/scenes referenced in code, including
`tt_porn_classifier_v2.0.model`, `NoiseDetect`, `speaker_encoder1.model`,
`nodehub_clip_d128_ilasdk`, `ohr_android`, `dm_sort_tflite_batch`.

Obscured layer: 52 ZIP archives named `libdex_df_*.so` (95.6 MB),
10 `\x7fKOM` custom containers (29.3 MB, unreadable), 2 `NBL1`,
`ep_plugin_mock.epmock` 2.62 MB at entropy 7.9999.
