# Prior-art / claim-source lane: TikTok lie-down detector

Date: 2026-12-17. Web research only; no binary work in this lane. Grades: corroborated / single-source / contradicted / unknown. "Corroborated" means an independent source with its own artifacts or method, not a repeat of the original post.

## Bottom line

1. The lie-down detector is not single-source anymore. An independent static analysis of TikTok Android 47.7.3 (Sairam Kotha series, Nov 2026) describes `SmartHARService` sampling accelerometer/gyroscope, a `har_predict` classifier with a lying code, `har_status` and `drowsy_state` riding with feed requests, and an `enhance_drowsy` state machine. That corroborates the mechanism, with a narrower effect than the video claims: confirmed drowsy state pauses prefetch/decoder pre-warm, not proven feed re-ranking.
2. Next-open prediction is corroborated by runtime capture: xander.bot (Dec 8-9, 2026, Android 48.1.4, rooted emulator + mitmproxy) found the server-pushed `kairos_casper_next_open_predict` ByteNN task and its labels uploaded at sample rate 1. Purpose (background prefetch before predicted open) remains speculation in that source.
3. Model count magnitude is corroborated, exact count is not: xander.bot counted about 70 server-pushed on-device tasks, 95 handler zips, 30 model files on 48.1.4. "25+", "31 names", and Ethan's "52 silent engines" are three different counting rules, none published with a census.
4. Weakest claims: unsent-text influencing For You (single-source, no independent artifact), and the "emergency batch / live push as last resort" framing (early batch request corroborated; live pull corroborated only as an in-app push trigger after dislike/report, per xander.bot).
5. No TikTok confirmation or denial of the Nov 3 claims found. No paper/repo/audit from Ayo; only the video, X posts, and a browser face-model demo.

## Provenance timeline

1. 2020-06-18: TikTok newsroom "How TikTok recommends videos" lists user interactions, video information, device/account settings (language, country, device type, lower weight). No motion/battery/unsent-text mention. Source: https://www.mayhemcode.com/2026/11/tiktok-runs-25-ai-models-just-to-pick.html
2. 2022-08: Felix Krause in-app browser research: TikTok iOS injected JS subscribing to keystrokes/taps on third-party sites; capability shown, collection not shown; TikTok said debugging/performance, denied collecting keystrokes. Sources: https://www.cyber.nj.gov/guidance-and-best-practices/social-media-security/social-media-sharing-more-than-what-you-post ; https://adeep.link/blog/tiktok-in-app-browser
3. 2025-02-19 / CHI 2025: West et al. (Univ. of Wisconsin-Madison) reverse-engineered TikTok/Instagram local ML: TikTok vision model processes camera frames while camera open, estimates age/gender, outputs to encrypted file, no evidence data left device. Sources: https://dl.acm.org/doi/10.1145/3714417 ; https://www.pure.ed.ac.uk/ws/portalfiles/portal/540299063/WestEtalCHI2025_ImpressivelyScary_ExploringUserPerceptions.pdf
4. 2026-11-03: Ayo Omolewa (@ayoships), co-founder a0.dev, posts "I reverse engineered tiktok" on X (4M+ views) and Instagram reel; on-screen count 31 model names, narration 25+. Method per Jeff Tang Nov 7: decompile, watch live GET/POST, extract payloads/variable names/comments. Sources: https://www.mayhemcode.com/2026/11/tiktok-runs-25-ai-models-just-to-pick.html ; https://phillipohren.com/resources/how-tiktok-recommends-videos ; https://www.tomato.blue/en/blog/tiktok-ayo-25-ai-reverse-engineering
5. 2026-11-05: Ayo follow-up: face age/gender/mood/attractiveness models extracted from ByteNN, browser demo at ayoships.com/tools/tiktok-face. A community GitHub project corroborated extractable face-model material only. Same sources as above. Fact-check carousel same day: details unproven, extensive collection confirmed by policy. Source: https://www.instagram.com/p/DfV6PWOm0Rd/
6. Nov 2026 (series, 47.7.3): Sairam Kotha static analysis, 4 parts + patterns post. Part 2 buffering loop, Part 3 enhance_drowsy sensor state machine, Part 4 inference gating/ByteNN. Sources: https://sairamkotha.hashnode.dev/how-tiktok-s-android-client-turns-a-prediction-into-a-buffering-decision ; https://sairamkotha.hashnode.dev/from-sensor-events-to-a-bedtime-detector-inside-tiktok-s-enhance-drowsy-code ; https://sairamkotha.hashnode.dev/7-on-device-ai-patterns-worth-copying-from-reading-tiktok-s-android-app ; https://medium.com/@sairamkotha/the-ai-code-in-tiktoks-android-app-hides-in-files-named-so-d2636c91bac6
7. 2026-11-26 and 2026-12-02: Ethan Lim (@ethanjlim) Android v47.9.3 posts: "52 SILENT ENGINES", ActivityPrediction/HandednessPrediction, 57 inputs, Wi-Fi SSID/BSSID upload, TypingTracker hashed keywords, SmartIdleDetectionServiceImpl, enhance_drowsy pause autoplay. Sources: https://www.instagram.com/reel/DgNNWF7s8wp/ (Nov 26) ; https://www.instagram.com/reel/DgbZHEEyivm/ (Dec 2)
8. 2026-12-08/09 captures, published Dec 2026: xander.bot Android 48.1.4 runtime + static: server rec_* scores in feed protobuf, about 70 Pitaya on-device tasks, kairos next-open, exit_reason, live_pull_video_lose_interest trigger, on-device rerank moves only ads/LIVE cards. Source: https://www.xander.bot/writeups/tiktok-android-48-1-4-feed-algorithm

## Claim grades

1. 25+ on-device AI models: CORROBORATED in magnitude, exact count UNKNOWN. xander.bot: 95 handler zips, 30 model files, about 70 tasks (48.1.4). Sairam: ByteNN/ByteDT runtimes, disguised dex archives. Ayo 25+/31 and Ethan 52 use unstated counting rules; server-pushed tasks also mean the set changes without an app update, so any fixed count is a snapshot.
2. har_predict lie_down_percent / walking / static / by_car: CORROBORATED mechanism. Sairam 47.7.3: SmartHARService (com.ss.android.ugc.aweme.ml.impl.har), accel+gyro at SENSOR_DELAY_GAME/UI, ring buffers, har_predict codes 0 static, 1 walking, 2 by car, 3 lying, 4 by subway; har_status + tilt codes in feed request context. Percent-field names specifically: Ayo (iOS overlay) + Ethan (Android ActivityPrediction) agree; no third source shows the exact *_percent fields. Note Sairam found status codes, which may be a different layer than percent probabilities.
3. Battery/charging/brightness/mute + 50 variables per batch: CORROBORATED in part. Sairam lists a partial 20-key feed-request context: har_status, tilt_pitch/roll, battery_pct/status, screen_brightness, volume_level, is_mute, is_headset, idle_ms, drowsy_state, thumb_zone, ohr_cluster. Exact 50+/58 count: single-source (Ayo overlay). TikTok privacy policy confirms collecting battery state, audio settings, keystroke patterns/rhythms, and pre-loading user content before save/upload. Source: https://www.tiktok.com/legal/page/row/privacy-policy/en (non-US, effective Jan 14 2027 version crawled; US policy updated Jul 15 2026 per fact-check carousel). Policy does not name motion/activity inference.
4. Unsent typed text collected: SINGLE-SOURCE for the specific mechanism, policy-adjacent. Ayo: typing-recommendation API captures raw_keyword. Ethan: TypingTracker sends typed_text length + hashed keywords even if deleted. No independent artifact found; Mayhem Code and Phillip Ohren both leave it unproven; LinkedIn analysis: evidence does not establish abandoned drafts influence For You (https://www.linkedin.com/posts/contextsdk_one-of-the-most-interesting-mobile-ai-stories-activity-7526199596067434496-zX7C). Krause 2022 shows keystroke-subscription capability in in-app browser only, collection denied by TikTok. Grade: collection UNKNOWN, feed influence UNKNOWN.
5. Emergency batch on predicted skipping: CORROBORATED narrower. Sairam: feed loop tracks skips/buffer, fires early batch (pull_type=4) when skipping speeds up, scales prefetch to predicted watch time (playtime_ml, SmartPlaytimePredictServiceImpl). "Predicts you will skip the rest of loaded videos" as a model claim: single-source framing of a corroborated prefetch loop.
6. Lost-focus live push: PARTIALLY CORROBORATED, framing disputed. Ayo: live_pull_lost_focus_video_feed pushes live into feed. xander.bot: live_pull_video_lose_interest is an innerpush trigger (2 dislike/report within 5s, then timer, in-app push toward LIVE), and the only on-device rerank moves ads/LIVE cards, organic items score 0. Feed-insertion-as-last-resort: not corroborated; in-app push: corroborated on 48.1.4 logged-out.
7. Dozed-off detection: CORROBORATED. Sairam: SmartIdleDetectionServiceImpl + enhance_drowsy three-state machine (awake/candidate/confirmed), bed posture = har lying or tilt codes, confirmed pauses prefetch and decoder pre-warm. Ethan: lying + no touch 180s logs enhance_drowsy and pauses autoplay (autoplay pause not in Sairam; effect discrepancy UNKNOWN, may be version/config difference).
8. Next-open prediction / keep-warm: CORROBORATED prediction, purpose UNKNOWN. xander.bot: kairos_casper_next_open_predict ByteNN task, 38 standardized inputs, prediction_minutes/cold_start_prob, labels uploaded sample rate 1. Background-start purpose is speculation in-source.
9. Pre-play recommend scores (rec_skip/finish/like/comment/follow/staytime): CORROBORATED as server outputs. xander.bot runtime capture: feed protobuf carries 16 action probabilities per item plus rec_* strings; app echoes them back in play_time events. These are server model outputs, not on-device computation; video framing on this point was accurate.
10. Ethan-only claims: 52 engines UNKNOWN (counting rule unstated); 57 inputs UNKNOWN; HandednessPrediction PARTIALLY CORROBORATED (Sairam thumb_zone left/right in feed context; percent fields single-source); Wi-Fi SSID/BSSID upload SINGLE-SOURCE (policy location/Wi-Fi authorization is adjacent, not proof of upload); predicted_age_group PLAUSIBLE/UNKNOWN (academic face age model + Canadian regulators Sep 2025 age-group estimation per Medium summary; exact field single-source); TypingTracker hashed keywords SINGLE-SOURCE.

## ByteNN public documentation

1. ByteNN is ByteDance's on-device inference engine, referenced in ByteDance papers as backend comparable to MNN/TFLite with app-specific optimizations: https://arxiv.org/html/2603.21508v1
2. SparseByteNN paper (mobile inference acceleration, ARM/WebAssembly kernels): https://ar5iv.labs.arxiv.org/html/2310.19509
3. Public Maven artifacts exist (bytenn AAR versions in gsdk/effectsdk POMs): https://artifact.bytedance.com/repository/ttgamesdk/com/bytedance/ttgame/gsdk__module__bytenn__api__i18n__release/1.0.1/gsdk__module__bytenn__api__i18n__release-1.0.1.pom
4. In TikTok Android: libbytenn.so runtime (OpenCL/NEON), libbytennllm.so, libByteAIDT.so decision-tree engine; concrete AI classes hide in ZIP archives with .so names, loaded via IByteNNSpi. Source: https://medium.com/@sairamkotha/the-ai-code-in-tiktoks-android-app-hides-in-files-named-so-d2636c91bac6
5. No public ByteNN developer documentation portal found; papers + artifacts + reverse engineering are the public record.

## Copycat risk

1. Ethan after Ayo (Nov 26/Dec 2 vs Nov 3), same hook ("knows you're lying down"), same claim set: copycat risk REAL for framing. Against pure copy: different platform/version (Android 47.9.3 vs Ayo iOS overlay), distinct identifiers not in Ayo's video (ActivityPrediction, HandednessPrediction, TypingTracker, SmartIdleDetectionServiceImpl, predicted_age_group, Wi-Fi BSSID), and SmartIdleDetectionServiceImpl matches Sairam's independent decompile. Verdict: likely rode the viral topic, plausibly with own decompile; treat Ethan as weak corroboration, not independent proof.
2. Sairam series: detailed class-level decompile of 47.7.3 with evidence boundaries and unknowns; depth and distinct findings (disguised dex archives, pull_type=4, tilt codes) make copycat unlikely. Publication after Ayo means topic selection may be reactive; artifacts read as own work.
3. xander.bot: runtime captures, hashes, protobuf field paths, second-reviewer check; strongest independent source. Logged-out emulator limits: regular-user/logged-in behavior UNKNOWN.
4. Repeaters (explainer videos, Medium/Mayhem/Tomato/Phillip Ohren): explicitly flag unverified status; not corroboration. Tomato Blue: no paper/repo/audit for behavioral claims, TikTok no response. Mayhem Code: no full writeup found, unsent-DM unproven.

## Unknowns

1. Whether har percent fields and status codes are the same pipeline or separate layers; which versions/regions/experiments enable HAR.
2. Server use of har_status/drowsy_state/device context in ranking: no source establishes it; all client-side sources mark server behavior invisible.
3. Unsent-text collection and any feed use.
4. Exact model/task count under any stated counting rule, and how many run for a regular logged-in user vs downloaded/dormant.
5. TikTok's position: no confirmation/denial found as of 2026-12-17.
6. iOS-specific equivalents: Ayo overlay is iOS; all independent corroboration is Android. Cross-platform parity UNKNOWN.

## Verbatim query log

Neutral-first (no answer-bearing terms):
1. TikTok reverse engineered on-device models November 2026
2. TikTok privacy policy sensor data motion activity collection disclosure
3. TikTok telemetry research keystroke in-app browser study
4. ByteNN ByteDance on-device inference framework documentation
5. TikTok Android static analysis sensors activity recognition drowsiness 47.7.3
6. TikTok on-device machine learning models academic study CHI 2025 face model

Disconfirming/rival:
7. ayoships TikTok claims unverified fact check criticism
8. TikTok typing recommendation raw_keyword unsent message search (known-item identifier raw_keyword from claim)

Known-item lookups (identifiers from claims, labeled):
9. "lie_down_percent" TikTok

Direct page opens (URLs from search results):
10. https://www.xander.bot/writeups/tiktok-android-48-1-4-feed-algorithm
