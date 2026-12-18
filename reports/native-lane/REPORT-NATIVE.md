# Native Libraries Lane: TikTok Android v47.9.3

Pin verified: `tiktok-47-9-3.xapk` sha256 `36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48`, 443,404,470 bytes. Static only; nothing executed/installed/uploaded. Dex string census not redone (other lanes). Inventory script: `inventory.py`, full data `inventory.json`, carved slices in `slices/` with hashes in `extract.py` output record below.

## Inventory

1. 280 split APKs in XAPK (base `com.zhiliaoapp.musically.apk` 71.2 MB, `df_a_dex.apk` 91.6 MB, `config.arm64_v8a.apk` 53.2 MB, `config.armeabi_v7a.apk` 50.0 MB, dynamic-feature `df_*` splits, locale/density configs).
2. 598 `.so` entries total, 591.2 MB uncompressed across both ABIs: 300 arm64-v8a, 298 armeabi-v7a. 300 unique arm64 library names.
3. Largest arm64: `libeffect_plugin.so` 30.6 MB (camera effects), `libv8_libfull.cr.so` 19.5 MB, `liblyrax.so` 15.9 MB, `libttvesdk_plugin.so` 14.4 MB, `libdex_df_ship.so` 14.0 MB (dex-in-so packaging), `libmedia.so` 10.9 MB.

## Inference engine stack (native, verified in bytes)

1. ByteNN: `libbytenn.so` 3,131,264 B (config.arm64_v8a, sha256 `3184464f...20cb`), `libbytennwrapper.so` 51,232 B, `libbytennllm.so` 1,672,960 B + `libbytennllm-jni.so` 149,560 B (df_ship). Backends in strings: CPU, OpenCL/GPU, DSP, NPU, APU with fallback chains. JNI: `com.ss.bytenn.API` nativeCreateEngineInstance/nativeInference/nativeInitEngine/nativeSaveModel, training surface present (nativeGetEngineGradient, nativeSetOptimizer, nativeStep: on-device training API exists in the wrapper). LLM JNI: `com.tiktok.android.bytenn.llm.jni.LLMNative` nativeLoad/nativeGenerate/nativeChatAsync/nativeVitForward/applyLoraAdapter.
2. Pitaya (server-pushed task/model distribution): `libAndroidPitayaCore.so` 6,226,312 B (df_pitaya, sha256 `58a7414f...63a6b4`, 2,092 dynsyms), `libAndroidPitayaProxy.so` 34,912 B, `libPitayaBdComponent.so` 100,176 B, `libTTNativeML.so` 198,552 B, `libByteAINN.so` 51,096 B (links libbytenn + PitayaCore). Strings: `/api/v4/pitaya/distribute`, `/api/v1/pitaya/feature/fetch`, feature-store SQLite schema (feature_name/value/timestamp), predict/label logging table (model_name, model_version, input_data, predict, label), task types Engine/MinPy/nativeML/resource. JNI: `com.bytedance.pitaya.*` PTYFeatureSchema nativeCollectSchema, PTYCloudFeature nativeGetCloudUserFeature/nativeGetUEFeature, Hardware nativeOnHardwareLoad, PitayaLite nativeLoadStrategy/nativeRunStrategy/nativeShouldSample.
3. LiteRT/TFLite: `libLiteRt.so` 5,392,000 B + `libLiteRtClGlAccelerator.so` 2,827,256 B + `liblitert_jni.so` 530,776 B (df_ship). JNI `org.tensorflow.lite.NativeInterpreterWrapper`.
4. ClientAI bridge: `libclient_ai_impl_df_jni.so` 198,712 B links libbytenn; JNI `com.tiktok.clientai.android.bytenn.bridge.ByteNNNativeBridge` runByteNN/runByteNNWithPtr, OCR/object-detection post-processors, LiteRT image inference bridge. Vision-shaped, not HAR-shaped.
5. Speech: `libspeechspg.so` 8.7 MB, `libspeechsdk.so`. OCR split `df_ccdc_impl_ocr`. Gemini Nano split `df_gemini_nano` present.

## HAR / sensor native surface

1. No HAR-named native library exists among 300 arm64 libs. No lib matching har/sensor/activity/drowsy/gesture/predict/kairos by name.
2. `libmotion.so` 575,608 B is a false friend: Bullet physics (`btRigidBody`, `MotionState`, JNI `com.bytedance.interaction.game.ext.motion.MotionSdk`) for interactive/game content. Not activity recognition.
3. Strings sweep of all 12 carved inference slices (ByteNN, Pitaya, TTNativeML, ByteAINN, LiteRT, client_ai, motion): zero hits for `lie_down`, `har_predict`, `har_status`, `drowsy`, `SmartHAR`, `ActivityPrediction`, `walking_percent`, `by_car`, `kairos`, `next_open`, `accelerometer`, `gyroscope`, `sensor`. Only hit: `Genymotion` in LiteRT (emulator detection string).
4. No JNI bridge in any carved slice links a Java HAR/activity class to native code. JNI surfaces found are Pitaya feature/task, ByteNN engine, ByteNN-LLM, ClientAI vision, LiteRT, MotionSdk physics.

## Crypto / network native

`libsscronet.so` 5.1 MB (Cronet), `libttquic.so` 4.8 MB (QUIC, df_live_quic), `libttcrypto.so` 1.2 MB, `libttboringssl.so` 395 KB, `libEncryptor.so`, `libpns_crypto.so`, `libmetasec_ov.so` 2.1 MB, `liboecsec_ov.so` 1.4 MB (security/anti-tamper shaped names; function UNKNOWN from name alone).

## Model-format assets

Only 2 bundled `.model` assets in base APK: `assets/model/ttfacemodel/tt_face_v11.1.model` 888,558 B and `assets/model/ttfaceattrmodel/tt_face_attribute_age_v2.0.model` 158,986 B. Magic: protobuf-like header with embedded name strings (`tt_face_...`, `tt_fsnew...`), consistent with ByteNN model format; not TFLite (`TFL3`) or ONNX magic. No HAR model asset bundled. Model supply is therefore predominantly server-pushed via Pitaya distribute, consistent with prior-art lane counts; bundled census alone cannot settle model count.

## Verdict: HAR inference native, Java, or unknown

UNKNOWN, leaning Java/heuristic-or-Pitaya-task, with evidence:

1. No dedicated native HAR library, no HAR strings/symbols/JNI in the inference stack slices. If HAR inference were a bundled native ByteNN model, a model asset or task name would be expected in assets or Pitaya strings; none found in this lane's coverage.
2. Pitaya can deliver server-pushed tasks/models at runtime (distribute endpoint, handler AOT ABI strings), so a HAR model could arrive post-install and be invisible in the shipped XAPK. Absence here does not refute runtime HAR inference.
3. Sensor sampling (accel/gyro) on Android is normally Java/Kotlin SensorManager; native sensor access would need `libandroid` ASensorManager imports. Carved inference libs do not link sensor APIs visibly; `libmotion.so` links libandroid for physics/game, not HAR.
4. Therefore: shipped-binary evidence supports HAR logic living in Java/dex (other lanes' territory) and/or server-pushed Pitaya tasks, not in a bundled native engine. Exact split UNKNOWN.

## Unknowns

1. Server-pushed Pitaya task/model set at runtime (names, count, HAR presence) — not in shipped bytes.
2. Whether HAR percent fields are computed by ML, heuristic thresholds, or OS activity APIs — dex lane question, not settled here.
3. Function of security libs (metasec/oecsec) beyond name shape.
4. armeabi-v7a slices not carved (arm64 only); name inventory covers both.
5. Whether ByteNN on-device training API (gradient/optimizer/step) is exercised by any shipped feature — string/symbol presence only.
6. iOS parity — no iOS binary.

## Coverage

280 splits inventoried; 598 .so entries; 12 inference/motion slices carved and string/symbol swept (17 MB); model-asset extension census across all splits (9 modelish assets, 2 true .model). Whole-binary decompilation not attempted (RAM discipline).
