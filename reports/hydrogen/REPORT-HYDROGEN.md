# Hydrogen Model-Census Report — TikTok Android v47.9.3

- **Seat / Lane:** Hydrogen (independent model-census lane)
- **Target Binary:** `/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk`
- **SHA-256 Pin:** `36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48` (**VERIFIED**)
- **Methodology:** Static-only streaming sequential zip inspection across all **280** APK splits inside the XAPK (`census.py` -> `census_output.json`), DEX string-table & bytecode reference tracing, and native `.so` string/magic scanning. No APK execution, no installation, no network uploads.
- **Kept Script & Data:**
  - [census.py](file:///home/hatch/workspace/tiktok-har-re/findings/hydrogen/census.py)
  - [census_output.json](file:///home/hatch/workspace/tiktok-har-re/findings/hydrogen/census_output.json)

---

## 1. Executive Summary

1. **Pin Check:** Exact match (`36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48`).
2. **Bundled ML Model Census:** **13** unique bundled ML model assets across 280 APK splits (0 SHA-256 duplicates), plus **12** non-ML blobs inspected and excluded:
   - **2** ByteDance `.model` assets in `com.zhiliaoapp.musically.apk` (`tt_face_v11.1.model`, `tt_face_attribute_age_v2.0.model`).
   - **11** Microblink BlinkCard `.rtttl` payment-card OCR/liveness neural assets in `df_ccdc_impl_ocr.apk` (referenced by SHA-256 inside `lib/arm64-v8a/libBlinkCard.so`).
   - **0** `.tflite`, `.onnx`, `.param`, `.pt`, `.pth`, or `.bytenn` asset files shipped anywhere in the XAPK (and **0** `TFL3` flatbuffer model blobs embedded in scanned `.so` files; `libLiteRt.so` has a single `"TFL3"` string/magic check).
3. **"25+ On-Device AI Models" Verdict:**
   - **Under a shipped-asset counting rule (files physically present in XAPK):** **Not defensible** (**13** bundled model assets total, or **2** excluding third-party Microblink BlinkCard OCR shards).
   - **Under a dynamic/referenced model-identifier counting rule (DEX + native `.so` loader tables):** **Defensible in capability/inventory terms (140+ distinct model paths/scenes)**—e.g., `libeffect_plugin.so` references **115+** distinct `.model`/`.bytenn`/`.pt` paths, `liblyrax.so` references **11** `/models/*.model` audio/RTC models, and DEX references **15+** PitayaML/Tars/ByteNN/LiteRT/MLKit scenes (`har_service_android`, `ohr_android`, `dm_sort_tflite_batch`, `NoiseDetect`, `NoiseLive`, `VqscoreLive`, `SharpPotential`, etc.). However, **string presence is not proof of download or runtime execution**; runtime presence of unbundled models is **unknown**.
4. **HAR / `lie_down_percent` Verdict:**
   - **No HAR/activity model asset is bundled** in the XAPK.
   - `lie_down_percent` is **not** Google Play Services `DetectedActivity` (`com.google.android.gms.location.DetectedActivity` has zero TikTok callers in scanned DEXes) and **not** foldable-hinge `device_posture`.
   - Instead, `lie_down_percent` is a Wire Protobuf field on `LX/06TX;` (`LX/06Xe.har_predict`) populated in `LX/065h;->LIZJ` from `"f_client_ai"` -> `"cur_har_last_result"` (`LX/06MI` -> `SmartHARServiceImpl` -> `HARService` `LX/06Sf;`), which captures raw Android `SensorManager` accelerometer/gyroscope/linear-acceleration data (`LX/09ZM;`) and invokes a **dynamically fetched** `mlsdk` / `PitayaML` model (`SmartHARExperiment$SmartHarModel` -> `LX/09Jr;` -> `LX/0918` scene `"har_service_android"`).
   - **Labels:** HAR model runtime execution = **unknown**; network transmission of `lie_down_percent` (`LX/06Xe.har_predict` via `LX/065e;->LIZ` / `feed_carry` / `pitaya_info` / `DramaFeedRecommendServiceImpl`) = **could-send** (gated by `LX/06R8` `PerformanceParamsWithRequestConfig` and `SmartHARService.enable()`).

---

## 2. Complete Bundled Asset Census (25 Entries Across 280 Splits)

### 2.1 Bundled ML Model Assets (13 Unique Assets, 0 Duplicates)

| # | Name | Size (bytes) | Split / Path | SHA-256 | Dedupe | Classification | Evidence / Notes |
|---:|---|---:|---|---|---|---|---|
| 1 | `tt_face_v11.1.model` | 888,558 | `com.zhiliaoapp.musically.apk` :: `assets/model/ttfacemodel/tt_face_v11.1.model` | `c4b081d04f6829f7cd5849abca0941891f1a7f2cb250efd7f0e42fece5426610` | unique | `face/vision` | Header contains `tt_fsnew_v2.1` and `det`; face detection/landmark model. |
| 2 | `tt_face_attribute_age_v2.0.model` | 158,986 | `com.zhiliaoapp.musically.apk` :: `assets/model/ttfaceattrmodel/tt_face_attribute_age_v2.0.model` | `d216c4bdc93239e418d83b734d617380dc8cf8db744f38e158f6f4e41cfbdca2` | unique | `face/vision` | Header contains `tt_face_attribute_age_v2`; face age-attribute estimation model. |
| 3 | `Model_1118d9d674e23996f70c6416b2bf5a6ce6ef24a6ad2c92f0ddd1e198e5f05305.rtttl` | 19,100 | `df_ccdc_impl_ocr.apk` :: `assets/microblink/blinkcard/Model_1118...05.rtttl` | `5175cfccf687db041900edf58775cdda68553977e043941166fc63d26d460298` | unique | `face/vision` (payment-card OCR) | Microblink BlinkCard model (obfuscated `.rtttl` ext); referenced by SHA-256 in `libBlinkCard.so`. |
| 4 | `Model_349432d66ef2b216155673b634f7d5c47795bed35719b954f726b5f0856740f3.rtttl` | 48,315 | `df_ccdc_impl_ocr.apk` :: `assets/microblink/blinkcard/Model_3494...f3.rtttl` | `70c2d6e2db5739948f6b25c691454328e64fee3de381b19d4f984d238f201e2c` | unique | `face/vision` (payment-card OCR) | Microblink BlinkCard model; referenced by SHA-256 in `libBlinkCard.so`. |
| 5 | `Model_3b11c3ffacbbf390b932fb9a7024f1a0016f66281ea8c790f8b5903374ad89c2.rtttl` | 268,709 | `df_ccdc_impl_ocr.apk` :: `assets/microblink/blinkcard/Model_3b11...c2.rtttl` | `baae6d2360a3ce299b13b0750f6f8f21d4eb9961031b1cb6318bb59c29ca2d65` | unique | `face/vision` (payment-card OCR) | Microblink BlinkCard model; referenced by SHA-256 in `libBlinkCard.so`. |
| 6 | `Model_47a2b4fe3503a673b9119db53c50711a9f9ae9b3ada515a534fdbd8013623d43.rtttl` | 336,957 | `df_ccdc_impl_ocr.apk` :: `assets/microblink/blinkcard/Model_47a2...43.rtttl` | `f088377e3391855d5ada5ff4001c89fdb6acd29a40f25b346bc988c6e84f4f50` | unique | `face/vision` (payment-card OCR) | Microblink BlinkCard model; referenced by SHA-256 in `libBlinkCard.so`. |
| 7 | `Model_830c13896f96c1cb6d5cad725f44e6aae470f8672d640d20b3272ed4bb839699.rtttl` | 257,023 | `df_ccdc_impl_ocr.apk` :: `assets/microblink/blinkcard/Model_830c...99.rtttl` | `ee18e0f7a9b964eb2fb4dd08abe6f5017f0ae9486f308c9a27d65e81dcc85aa8` | unique | `face/vision` (payment-card OCR) | Microblink BlinkCard model; referenced by SHA-256 in `libBlinkCard.so`. |
| 8 | `Model_9f6734be0f5c1e4f3c6c621f4a72db8241feaf7c8705dc68a9cc07a7b634ee85.rtttl` | 83,628 | `df_ccdc_impl_ocr.apk` :: `assets/microblink/blinkcard/Model_9f67...85.rtttl` | `c0d8dca352eef82edbfcb63465f656783e5cdda57b435104c25b1a552ddd6263` | unique | `face/vision` (payment-card OCR) | Microblink BlinkCard model; referenced by SHA-256 in `libBlinkCard.so`. |
| 9 | `Model_b9263312a9b623d1a3b75b643ccdcbc36aae52c278d721443468147c50e44583.rtttl` | 268,261 | `df_ccdc_impl_ocr.apk` :: `assets/microblink/blinkcard/Model_b926...83.rtttl` | `8cd96554162a2b0b7d413d95b3d99da6cfd8e84caa499714f034850f788cbcd7` | unique | `face/vision` (payment-card OCR) | Microblink BlinkCard model; referenced by SHA-256 in `libBlinkCard.so`. |
| 10 | `Model_cc1fab8df49d9a21de6c7b76ccf0dac40b17fcfb7073cc520eca073cbf8e33e9.rtttl` | 3,733 | `df_ccdc_impl_ocr.apk` :: `assets/microblink/blinkcard/Model_cc1f...e9.rtttl` | `61e33f9748bd27c4e2bb88fc677e05a8517b018fbc3d9899b6e9e852a627dcc0` | unique | `face/vision` (payment-card OCR) | Microblink BlinkCard model; referenced by SHA-256 in `libBlinkCard.so`. |
| 11 | `Model_e946dc0b1d15d7dd6ab8b936593bd77a07a9d8a5fa7a803e531713a6f5d2eab6.rtttl` | 1,028,079 | `df_ccdc_impl_ocr.apk` :: `assets/microblink/blinkcard/Model_e946...b6.rtttl` | `5b531081f2d15eda91f1598089281c4a887a4990325eac3f66ffbf23de359e8f` | unique | `face/vision` (payment-card OCR) | Microblink BlinkCard model; referenced by SHA-256 in `libBlinkCard.so`. |
| 12 | `Model_ee471cb6e7b68287281f761c2b05221043b9b059c6cea9132523ab2981f9a7ca.rtttl` | 2,245,025 | `df_ccdc_impl_ocr.apk` :: `assets/microblink/blinkcard/Model_ee47...ca.rtttl` | `74174713ad1974152b8a5d92405b91bf84ee515a36f5691f7314a6b4720f352c` | unique | `face/vision` (payment-card OCR) | Microblink BlinkCard model; referenced by SHA-256 in `libBlinkCard.so`. |
| 13 | `Model_f132d1bd7614b1274fafb8a41ec6c047b84b2a43654ae2da5ddd78a2765601c6.rtttl` | 834,809 | `df_ccdc_impl_ocr.apk` :: `assets/microblink/blinkcard/Model_f132...c6.rtttl` | `00caf18a73114c05903ddb448afbd1191ff07825a318664fcc82360ce7e9290d` | unique | `face/vision` (payment-card OCR) | Microblink BlinkCard model; referenced by SHA-256 in `libBlinkCard.so`. |

- **Bundled category counts:** `face/vision`: **13** (2 ByteDance face + 11 Microblink BlinkCard OCR); `audio`: **0**; `ranking/recommendation`: **0**; `activity/HAR`: **0**; `safety`: **0**; `other`: **0** (or 11 if Microblink OCR is placed in `other` rather than `face/vision`).

### 2.2 Non-ML Blobs Inspected & Excluded (12 Entries)

| Name | Size (bytes) | Split / Path | SHA-256 | Classification | Reason |
|---|---:|---|---|---|---|
| `DebugProbesKt.bin` | 1,738 | `com.zhiliaoapp.musically.apk` :: `DebugProbesKt.bin` | `ae8a082dd609313835ba93c3ef479a3af9903977d7bdc81df45bbd209ec7d0da` | `non-ML blob` | Java classfile (`0xCAFEBABE`) for `kotlin/coroutines/jvm/internal/DebugProbesKt`. |
| `ep_plugin_mock.epmock` | 2,621,440 | `df_camera_biz.apk` :: `assets/ep_plugin_mock.epmock` | `56dfb849cf6949a41f1768b4ab2ab3c0caff11baf9d5fff3f63b14086c9d8cc6` | `non-ML blob` | Exact 2.5 MiB (`2,621,440`-byte) high-entropy mock/padding blob in `df_camera_biz`; 0 references in DEX or scanned `.so` tables. |
| `MetadataProto_default` | 1,709 | `com.zhiliaoapp.musically.apk` :: `assets/MetadataProto_default` | `6cfb5fca759010b78551845791339ab792bc6a8aae55e56043c34fc9be913742` | `non-ML blob` | Java serialized object (`0xACED0005`) containing phone-number regex metadata. |
| `ph_index` | 1,756 | `com.zhiliaoapp.musically.apk` :: `assets/ph_index` | `bb628253f8a6bec502dcf225bd0e80184808c31e3dddc36e78f09e040294c5ce` | `non-ML blob` | Zstd-compressed `PhoneNumberMetadataProto_*` index. |
| `ph_raw` | 42,967 | `com.zhiliaoapp.musically.apk` :: `assets/ph_raw` | `1900b438d2755fd62e68bf2239a0dc8026379e29482a12887e1d303aaa7f4b99` | `non-ML blob` | Zstd-compressed `PhoneNumberMetadataProto` serialized regex table. |
| `nd` | 5,424 | `com.zhiliaoapp.musically.apk` :: `assets/nd` | `b167b68ac584741324ea74f4429274b4e926ad1300c51f1684893bc25aa3c89a` | `non-ML blob` | 32-bit x86 ELF shared object (`0x7F454C46`). |
| `na.czl` | 2,094 | `com.zhiliaoapp.musically.apk` :: `assets/na.czl` | `e3302e023616e1a4df27662b882b2d11fb28271bd12907d944a3deda38e51832` | `non-ML blob` | Length-prefixed XOR-encoded path/string table (anti-tamper/env probe). |
| `duet_default_layout.zip` | 20,569 | `com.zhiliaoapp.musically.apk` :: `assets/duet_default_layout.zip` | `6cf824f4366875bd919f402c3961769ca32713214ce480c43699c535459e6c0a` | `non-ML blob` | AmazingFeature shader/JS/scene bundle (`faceDetect: false`, `nodes: [blit_0]`). |
| `reshape.zip` | 14,966 | `com.zhiliaoapp.musically.apk` :: `assets/reshape.zip` | `326f22a226c0464e420e218b8c7afa294b618bdd36ae5ac03ef4a9cad27f545f` | `non-ML blob` | AmazingFeature shader/Lua bundle; `algorithmConfig.json` only names external `alg_model: ["tt_face", "tt_face_extra"]` (no weights inside). |
| `smooth.zip` | 19,479 | `com.zhiliaoapp.musically.apk` :: `assets/smooth.zip` | `b868403800a845104663896ba44b6d93792156c877d1e524852174629fa6fe30` | `non-ML blob` | AmazingFeature GLSL/Lua skin-smoothing shaders (`SmoothV6.lua`, `.xshader`/`.frag`/`.vert`). |
| `ttlive_composer.zip` | 906 | `com.zhiliaoapp.musically.apk` :: `assets/ttlive_composer.zip` | `21059327c2b636bc186c0b6c5a8a06aa53a105aab7dd19931423276aa2e079ac` | `non-ML blob` | Live composer JSON metadata only (`config.json`, `content.json`). |
| `ttlive_smooth_local.zip` | 20,623 | `com.zhiliaoapp.musically.apk` :: `assets/ttlive_smooth_local.zip` | `99a50a278ff6ec05a4b2c207b7a429f3cbd94921d3467f187be51f615b156462` | `non-ML blob` | AmazingFeature GLSL/Lua skin-smoothing shaders (`SmoothV6.lua`). |

*(Note: `com.zhiliaoapp.musically.apk` also ships `assets/s-appsflyer/a-`..`d-` and `assets/s-google/google.p12`, which are AppsFlyer/Google-API assets, non-ML.)*

---

## 3. ByteNN / Inference Loader & Model-Name Strings in DEX & Native `.so`

### 3.1 On-Device ML Runtimes & Loader Strings Found in DEX / Native Splits

1. **ByteNN Core (`config.arm64_v8a.apk` + `com.zhiliaoapp.musically.apk`):**
   - Native libs: `lib/arm64-v8a/libbytenn.so` (3,131,264 B), `lib/arm64-v8a/libbytennwrapper.so` (51,232 B).
   - DEX loader classes (`classes6.dex`, `classes9.dex`, `classes14.dex`, `classes15.dex`): `Lcom/ss/bytenn/API;`, `Lcom/ss/bytenn/ByteNNConfig;`, `Lcom/ss/bytenn/Tensor;`, `Lcom/ss/bytenn/LossInfo;`.
   - Loader strings (`classes6.dex`, `df_a_dex/classes28.dex`, `df_ship/classes2.dex`):
     - `INVOKESTATIC_com_ss_bytenn_API_com_ss_android_ugc_aweme_lancet_LoadSoLancet_loadLibrary` (`libbytenn.so`, `bytennwrapper`)
     - `byteNN create engine failed with code `, `byteNN init engine failed with code `, `byteNN get engine input failed with code `, `byteNN inference get output failed with code `, `bytenn_forward_type`, `bytenn disabled, please config bytenn. model type: `
     - `NoiseDetect: byteNNForwardType is not 0 or 1`, `NoiseLive: byteNNForwardType is not 0 or 1`, `VqscoreLive: byteNNForwardType is not 0 or 1`, `SharpPotential: byteNNForwardType is neither 0 nor 1`.
   - `libbytenn.so` plugin search paths: `/data/data/com.ss.android.ugc.aweme/files/plugins/com.ss.android.ies.mira.bytenn` (plus `aweme.lite`, `lemon.lv`, `article.video`).

2. **ByteNN-LLM & Tars Pipeline (`df_ship.config.arm64_v8a.apk` + `com.zhiliaoapp.musically.apk`):**
   - Native libs: `lib/arm64-v8a/libbytennllm.so` (1,672,960 B, contains `tokenizer.ggml.model`), `lib/arm64-v8a/libbytennllm-jni.so` (149,560 B), `lib/arm64-v8a/libclient_ai_impl_df_jni.so` (198,712 B).
   - DEX loader classes: `Lcom/tiktok/android/bytenn/llm/IByteNNSpi;`, `ByteNNSpiImpl`, `LLMNative`, `Lcom/tiktok/clientai/android/bytenn/bridge/ByteNNNativeBridge;`, `TarsOcrPostProcesserNative`, `com.ss.android.ugc.aweme.ml.tars.task.ByteNNNativeTask` (`ByteNNNativeTask.kt`).
   - Loader strings (`df_ship/classes.dex`): `bytennllm`, `bytennllm-jni`, `ByteNN-LLM`, `LanguageModelTask@fc90.generateWithByteNN$1`, `Invalid local ByteNN model resource `, `Local ByteNN model file does not exist: `, `bytenn_model_path`, `bytenn_resource: model=`, `runByteNN`, `runByteNNWithPtr`.

3. **LiteRT / TFLite & Gemini Nano (`df_ship`, `df_gemini_nano`, `df_im_bootfinish`, `df_a_dex`):**
   - Native libs (`df_ship`): `lib/arm64-v8a/libLiteRt.so` (5,392,000 B), `libLiteRtClGlAccelerator.so`, `liblitert_jni.so`.
   - DEX classes: `Lcom/google/ai/edge/litert/CompiledModel;`, `Environment`, `AiPackModelProvider`, `AndroidTarsClassificationBackend` (`df_im_bootfinish`), `GeminiNanoExecution` (`df_gemini_nano` with `ON_DEVICE_IMAGE_CAPTIONING_MODEL_DOWNLOAD`, `com.google.mlkit.%s.models`, `TFLITE_INTERNAL_ERROR`).
   - `df_a_dex/classes19.dex`: `dm_sort_tflite_batch`, `df_ship/classes.dex`: `LiteRT output is missing bytenn_output`.

4. **Pitaya / Client-AI / SmartML (`com.zhiliaoapp.musically.apk`, `df_pitaya`):**
   - Native libs (`df_pitaya`): `libAndroidPitayaCore.so`, `libByteAINN.so`, `libByteAIDT.so`, `libTTNativeML.so`, `libBDMicroPythonVM.so`, `libBDPythonVM.so`.
   - DEX classes: `SmartPitayaMLEngineRunner`, `SmartMLSceneServiceImpl`, `SmartClassifyServiceImpl`, `CaiStrategyCenterServiceImpl`, `PitayaResourceHelper`.

### 3.2 Model-Name & Scene-Name Strings Found in DEX and Native `.so`

- **DEX `.model` / `alg_model` / `TFLite` / `ByteNN` strings:**
  - `model/ttfaceattrmodel/tt_face_attribute_age_v2.0.model`, `model/ttfacemodel/tt_face_v11.1.model` (`base/classes.dex`)
  - `time_align_44k.model` (`df_a_dex/classes10.dex`)
  - `sami.model` (`df_a_dex/classes4.dex`)
  - `tt_face`, `tt_face_extra`, `tt_face_attribute_age`, `tt_face_attribute_exp`, `tt_face_extra_multiguest` (`df_a_dex/classes4,7,10,12,19.dex`, `base/classes3,11,13,15.dex`)
  - `nodehub_image_saliency`, `tt_c3_cls`, `nodehub_c3_300`, `nodehub_c1500`, `nodehub_c3_300_ilasdk`, `nodehub_clip_d128_ilasdk` (`df_a_dex/classes7.dex`, `base/classes13.dex`)
  - `dm_sort_tflite_batch` (`df_a_dex/classes19.dex`)
  - `NoiseDetect`, `NoiseLive`, `VqscoreLive`, `SharpPotential` (`df_ship/classes.dex,classes2.dex`)
- **DEX PitayaML / Client-AI scene & experiment identifiers (non-exhaustive sample of verified ML scenes):**
  - `har_service_android` / `smart_har_ml` (`SmartHARServiceImpl`, `SmartHARExperiment$SmartHarModel`)
  - `ohr_android` / `smart_ohr_service` (`SmartOHRServiceImpl`, `SmartOHRExperiment$SmartOhrModel`)
  - `SmartIdleDetectionServiceImpl`, `SmartFeedLoadMoreServiceImpl`, `SmartFeedPreloadServiceImpl`, `SmartFeedAdUIServiceImpl`, `SmartCDNRankServiceImpl`, `SmartPlaytimePredictServiceImpl`, `SmartPreloadCommentV2ServiceImpl`, `SmartPreloadCommentV3Service`, `SmartPreloadProfileV2ServiceImpl`, `SmartCommonPreloadServiceImpl`, `SmartBacktrackPredictServiceImpl`, `WeakNetworkPortraitServiceImpl`
  - `SmartSexualRecognitionExperiment` (`smart_sexual_recognition`), `SmartGameMLBBHeroRecognitionExperiment`, `SmartGameRestRecognitionExperiment`, `GameKeytimeRecognitionExperiment`, `SmartLivePreviewStreamExperiment`, `SmartPreviewGameMomentAIStrategyExperiment`, `SmartPrerenderExperiment`, `SmartSocialRecUserPopupConfig`, `pipo_client_ai_ocr`, `livesdk_client_ai_illegal_stream_detect`, `game_live_client_ai_simple_model`, `live_broadcast_har_model_for_driving_setting`, `search_smart_dynamic_tab_opt_model`, `search_smart_dynamic_tab_preload_model`, `network_smart_slice_model`, `smart_compile_model`, `studio_smart_synthesis_model_path`.
- **Native `.so` model-path tables (not bundled in XAPK except the 2 `tt_face*` assets):**
  - `df_camera.config.arm64_v8a.apk :: lib/arm64-v8a/libeffect_plugin.so`: **120** matched strings (~115+ distinct EffectSDK `.model`/`.bytenn`/`.pt` paths across face, hand, hair, body/skeleton/pose, 3D avatar, matting, depth, SLAM, SAMI audio AED/KWS `sami_aed_model/*`, `pornclsmodel/tt_porn_classifier_v2.0.model`, `swap_live/tt_swap_live_v1.0.bytenn`, `cloth_series_v1.0.bytenn`).
  - `config.arm64_v8a.apk :: lib/arm64-v8a/liblyrax.so`: **11** `/models/*.model` paths (`common_ainr.model`, `crn.model`, `howlnr.model`, `newreverbnr.model`, `pdns_freq.model`, `pdns_time.model`, `quality_v1.model`, `reverbnr.model`, `rooms_v2.model`, `rooms_v3.model`, `speaker_encoder1.model`).

---

## 4. Adjudication: Is "25+ On-Device AI Models" Defensible?

| Counting Rule | Count | Defensible? | Caveat |
|---|---:|---|---|
| **Rule A — Bundled model files shipped in XAPK** | **13** (2 ByteDance + 11 BlinkCard OCR) | **No** (13 < 25) | Only 2 ByteDance `.model` assets ship in `com.zhiliaoapp.musically.apk`; 11 `.rtttl` assets belong to Microblink BlinkCard in `df_ccdc_impl_ocr.apk`. |
| **Rule B — Shipped + DEX/SO-referenced on-device model names/scenes** | **140+** (115+ EffectSDK + 11 Lyrax + 15+ Pitaya/Tars/ByteNN scenes + 13 bundled) | **Yes** (inventory/capability) | Dynamic models are fetched at runtime (EffectPlatform, Gecko, PitayaML, Tars, MLKit); static analysis cannot verify which download or execute on a given device (**unknown**). |

---

## 5. HAR / Activity Recognition & `lie_down_percent` Evidence

1. **Bundled HAR/activity model asset?** **None** (0 bundled HAR/activity models in all 280 splits).
2. **Not Google OS `DetectedActivity` / Not Huawei `device_posture`:**
   - `com.google.android.gms.location.DetectedActivity` and `ActivityRecognitionResult` (`df_a_dex/classes23.dex`) have **zero callers** outside their own `Parcelable` boilerplate (`LX/1Jno`, `LX/1Jnp`).
   - `com.huawei.hardware.sensor.posture` / `com.hihonor.hardware.sensor.posture` (`base/classes8.dex`) relate to foldable hinge posture, not `lie_down_percent`.
3. **Actual Dataflow of `lie_down_percent`:**
   - **Protobuf definition (`base/classes4.dex`):** `LX/06TX;` (`extends com.squareup.wire.Message`) defines 4 `Double` fields: `by_car_percent`, `lie_down_percent`, `static_percent`, `walking_percent` (builder `LX/06Sc;`, adapter `LX/06Tc;`). It is embedded as `har_predict: LX/06TX` inside parent device/context protobuf `LX/06Xe;` (builder `LX/06Qy;`).
   - **Producer (`base/classes4.dex`, `classes5.dex`, `classes6.dex`):**
     - `LX/065h;->LIZJ` queries `FeatureServiceManager` for `"f_client_ai"` -> `"cur_har_last_result"` (`LX/06MI;->getFeatureInternal`), parses the returned map, and populates `LX/06Sc` -> `LX/06TX` -> `LX/06Xe.har_predict`.
     - `LX/06MI` reads `HARService` (`LX/06Sf;`, wrapped by `SmartHARServiceImpl`).
     - `HARService` (`LX/06Sf;`) uses `HarSensorManager` (`LX/09ZM;`) to register Android `SensorManager` accelerometer, gyroscope, and linear-acceleration sensors (`bpea-har_get_sensor_accelerometer`, `bpea-har_get_sensor_gyroscope`, `bpea-har_get_sensor_linear_acceleration`), builds `"har-inputs"`, and invokes `LX/09Jr;` (`implements LX/09Jp;`).
     - `LX/09Jr;->init` configures `LX/0918` (`SmartMLSceneService`) for scene `"har_service_android"` using `SmartHARExperiment$SmartHarModel` (`engineType` default `"mlsdk"`, `mlSdkPackageUrl`, `pitayaMLConfig`).
     - `LX/0A6p;->LIZJ` maps integer HAR class codes to labels including `'lying'`, `'bycar'`, `'driving'`, `'by_subway'`, `'phone_stand'`, `'screen_downward'`, `'screen_forward'`, `'screen_upward'`; `har_lie_bias` (`base/classes5.dex`, `df_a_dex/classes21.dex`) and `har_age_sec` (`df_a_dex/classes11,15.dex`) also appear in DEX.
   - **Callers of `LX/065h;->LIZJ`:** `LX/065e;->LIZ` (`"feed_carry"`, `"pitaya_info"`), `DramaFeedRecommendServiceImpl;->LIZ`, `LX/13QS;->LIZLLL`/`LJ` (feed refresh/loadmore), and `LX/0jwW`/`LX/0jwZ`/`LX/0jwa` (`SchoolPosts*`).
4. **Verdict & Labels:**
   - `lie_down_percent` is **backed by TikTok's ML-based `SmartHARService` / `HARService` pipeline over raw `SensorManager` IMU inputs** (with Java/Kotlin label mapping and bias/age tracking), **not** an OS `DetectedActivity` API call—but **no HAR model binary is shipped inside the XAPK** (it relies on runtime `mlsdk`/`PitayaML` download).
   - **HAR model runs on-device:** **unknown** (model not bundled; gated by `SmartHARExperiment`, `LiveHarConfig`, `LyraxSceneStrategySettings`, and remote package download).
   - **`lie_down_percent` network transmission (`LX/06Xe.har_predict`):** **could-send** (wired into `LX/06Xe` protobuf and feed/request signal builders `LX/065e` / `DramaFeedRecommendServiceImpl`, gated by `LX/06R8` `PerformanceParamsWithRequestConfig` and `SmartHARService.enable()`; static analysis cannot verify server-delivered flag values).

---

## 6. Named Unknowns (Unsmoothed)

1. **Runtime-downloaded models:** Exact set, sizes, architectures, and execution frequency of models fetched at runtime by PitayaML (`SmartPitayaMLEngineRunner`), `mlsdk` (`har_service_android`, `ohr_android`), Tars (`ByteNNNativeTask`), EffectPlatform (`libeffect_plugin.so`), Lyrax (`liblyrax.so`), and MLKit (`df_gemini_nano`) are **unknown** from static XAPK inspection.
2. **Server-side AB / feature gates:** Runtime values of `SmartHARExperiment`, `LiveHarConfig`, `LiveBroadcastHarModelForDrivingSetting`, `PerformanceParamsWithRequestConfig` (`LX/06R8`), `bytenn_ab_test`, and `TarsConfigFetcherImpl` are delivered dynamically and **unknown** statically.
3. **Opaque `ep_plugin_mock.epmock`:** `df_camera_biz.apk :: assets/ep_plugin_mock.epmock` (2,621,440 B) has no DEX or scanned `.so` references; its internal format and whether any external plugin reads it are **unknown** (classified as `non-ML blob` / mock asset based on name and lack of loader references).
4. **Obfuscated BlinkCard `.rtttl` internals:** The 11 `Model_*.rtttl` assets in `df_ccdc_impl_ocr.apk` are encrypted/obfuscated by Microblink; their exact layer architectures and individual sub-tasks (card detection vs. OCR vs. liveness) beyond `libBlinkCard.so` hash bindings are **unknown**.
5. **Non-scanned `.so` internals:** Only 10 key arm64 `.so` libraries were string-scanned for model filenames and `TFL3` magic; whether any minor `.so` outside that set embeds model weights is **unknown** (though no `.model`/`.tflite`/`.onnx`/`.param`/`.pt`/`.pth` asset files exist in any split).
