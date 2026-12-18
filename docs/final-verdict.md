# TikTok lie-down detector: final verdict

Date: 2026-12-17. Target: TikTok Android 47.9.3, com.zhiliaoapp.musically,
443,404,470 bytes, sha256 36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48.
Static analysis only. Nothing installed or executed. iOS binary not examined.

## Verdict on the video claims (@ayoships, @ethanjlim)

1. Lie-down detector: VERIFIED. har_predict{static,walking,lie_down,by_car}_percent
   in feed-request device_info (classes4.dex). Producer traced: raw
   accelerometer/gyroscope/linear-acceleration into SmartHARServiceImpl, then a
   runtime-fetched PitayaML model (scene har_service_android). Not an OS API:
   zero DetectedActivity callers. Gated by enable_har_predict; default unknown.
2. 50+ variables per batch: UNDERSTATED. Feed request is ~190 fields;
   device_info alone is 29, including battery, charging, brightness, room
   light, volume, thermals, keyboard languages, installed-app bitmaps
   (app_ads_detect_rsp: detect/install bitmaps, 2x64-bit each, versioned).
3. 25+ / 52 on-device models: UNVERIFIED as stated. 13 models ship in the
   binary (2 face, 11 OCR). 140+ model paths/scenes referenced in code.
   Runtime Pitaya catalog unknown (~70 tasks per prior art). Counting rule
   decides the number; neither creator stated one.
4. Recommend scores: VERIFIED as server outputs (rec_skip/finish/like/
   comment/follow), cached and logged client-side. Client does not compute them.
5. Emergency batch: NOT FOUND in 979 MB scanned. pull_type integer exists,
   semantics unknown.
6. Lost focus / live push: lost_focus + enable_pitaya_lost_focus present;
   live-push linkage unproven.
7. Dozed-off: enhance_drowsy state machine verified; confirmed effect is
   pausing prefetch/decoder pre-warm. Feed change unproven.
8. Next-open prediction: VERIFIED machinery (kairos_casper_next_open_predict,
   self-grading bg_predict/fg_truth). Background-start purpose unproven.
9. Unsent typed text: UNVERIFIED. raw_keyword is one string, zero references.
10. Handedness: VERIFIED structure (ohr_predict left/right percent).
    Age group + gender_probability classifiers present, destination unknown.

## Obscured layer

52 ZIP archives named libdex_df_*.so (95.6 MB), 10 unreadable KOM containers
(29.3 MB), 11 OCR models under .rtttl ringtone extension, ep_plugin_mock.epmock
2.62 MB at entropy 7.9999. HAR code itself is not obfuscated.

## Unknowns

Gate defaults and regular-user firing; server ranking use of any field;
runtime model catalog and weights; KOM/NBL1/epmock contents; clipboard and
Wi-Fi call-site triggers; iOS parity.

## Lane reports

findings/REPORT2.md (Neon), findings/hydrogen/REPORT-HYDROGEN.md,
findings/rea-lane/, telemetry-lane/, schema-lane/, config-lane/,
native-lane/, prior-art/, secondary/SYNTHESIS.md. Infographic:
infographic-v6.png via render_infographic.py.
