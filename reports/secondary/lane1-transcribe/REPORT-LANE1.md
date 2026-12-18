# Lane 1 — Transcribe reporting videos (secondary swarm, TikTok lie-down investigation)

Date: 2026-12-17 (ET). Method: `~/workspace/custom-skills/local-media-transcription/bin/mt transcribe <url>`
per `local-media-transcription/SKILL.md` (read first). Default auto route; both Ethan reels
routed `full-small`, grade **final** (small model, int8, beam 5, VAD on) — no tiny/triage
output is quoted anywhere in this report. Ayo transcript read from the existing cache, not
re-transcribed, per task.

## 1. Transcription outcomes

| Reel | URL | Result | Grade / route | Duration | Words | QA flags | Transcript |
|---|---|---|---|---|---|---|---|
| Ethan E1 | https://www.instagram.com/reel/DgbZHEEyivm/ | completed | final / full-small | 37.08 s | 151 | none | `ethan-DgbZHEEyivm-transcript.txt` (cache `c6af19e0806f_57932af9b826`) |
| Ethan E2 | https://www.instagram.com/reel/DgNNWF7s8wp/ | completed | final / full-small | 50.13 s | 198 | none | `ethan-DgNNWF7s8wp-transcript.txt` (cache `c398556afa41_e7745c08d206`) |
| Ayo | https://www.tiktok.com/@ayoships/video/7703977615165541663 (from cache acquisition record) | pre-existing, read only | final / chunked-small | 88.74 s | 370 | none | `ayo-transcript-copy.txt` (cache `10035a83d3d3_c75b42c26f4a`) |

Acquisition for both Ethan reels: yt-dlp, uploader "Ethan Lim", title "Video by ethanjlim".
Language detected en, probability 0.9996 (E1) / 0.9995 (E2). No fallback/caption/search
evidence was needed; nothing below is fallback presented as transcript.

Receipts (sha256):
- `ethan-DgbZHEEyivm-transcript.txt` e66c426d5425121fd7a0db098b8845ba20358540a936be1dbdfe2efb4b789f09
- `ethan-DgNNWF7s8wp-transcript.txt` 29fc8386f922e3d7bdae992500e304913ff0515902d3eb70bb2331a5e7718cf6
- `ayo-transcript-copy.txt` b905c348912382d991267e2c478a6468644f9dd34af9457ccdcbf673f3938397
- E1 transcript.json ac36ff6697523cf6fcd84271039d2065d962c9dfacdbbdf3bb1a27a9397110c8
- E2 transcript.json 32d54006a466a62a9d1c0224c54f18256217ce0517dc358288145d8b91acd841

### ASR caveats (load-bearing for identifier claims)

1. **Audio cannot carry spelling, casing, or underscores.** "predicted age group" and
   "enhanced drowsy" are what the small model heard. Rendering them `predicted_age_group`
   / `enhance_drowsy` is a normalization guess, not a transcript fact.
2. **Audio-only verdict.** This lane verifies spoken audio. Absence of a name below means
   absent from the *audio*; it does not rule out on-screen text overlays or captions, which
   this skill cannot OCR (documented gap: no tesseract/cv2/PIL).
3. Known tail ASR errors, not quoted as claims: E1 ends "This is Unpacking with Ethan,
   Felford." [35.240–36.860] and E2 ends "follow and I will post a part too."
   [47.160–50.100] — "Felford" / "part too" are almost certainly mis-hearings
   (e.g. "follow for more" / "part two"). E1 "to calculate to whether or not"
   [23.560–24.920] is likewise speech-or-ASR garble; the skip/like claim around it is clear.
4. Ayo timestamps are coarse chunk segments (~28–30 s each, chunked route), so Ayo rows
   carry segment ranges, not word-level times.

## 2. Headline finding

The two Ethan reels are near-duplicate cuts of the same script (E2 is the longer cut:
adds typing/deletion tracking, the age-group classifier line, "enhanced drowsy", and a
part-two tease; E1 adds the "software engineer at Big Tech" line and "all your Wi-Fi
names" phrasing). **Almost no code identifiers are spoken in either reel.** Exactly two
name-like items are presented as names by Ethan: "predicted age group" (both reels) and
"enhanced drowsy" (E2 only). Everything else is descriptive prose ("one model uses motion
sensors…", "57 possible inputs"). Ayo likewise speaks one name-like item: "recommend
scores". Total claims-table rows: 61 (E1 14, E2 19, Ayo 28); distinct name-like
identifiers spoken: 3.

## 3. Claims table — every variable / class / model / field claimed, verbatim

Counting rule: one row per claimed item instance per reel; compound lists (e.g. motion
states) are split so every named variable appears; the quote column is the exact ASR
segment text containing it. "Name" is verbatim as heard, not normalized to code style.

### Ethan E1 — DgbZHEEyivm (37 s)

| Name (verbatim) | Exact quote context | Reel | Timestamp (s) |
|---|---|---|---|
| 52 different AI models | "I found 52 different AI models that they have running on your phone." | E1 | 4.080–6.900 |
| motion sensors | "One model uses motion sensors to see if you're lying down," | E1 | 7.040–10.020 |
| lying down | "One model uses motion sensors to see if you're lying down," | E1 | 7.040–10.020 |
| walking | "walking, or even if you're right-handed or left-handed." | E1 | 10.340–12.460 |
| right-handed or left-handed | "walking, or even if you're right-handed or left-handed." | E1 | 10.340–12.460 |
| 57 possible inputs | "Their AI models track 57 possible inputs," | E1 | 12.660–15.060 |
| how hot your phone is | "including how hot your phone is," | E1 | 15.160–16.540 |
| battery percentage | "your battery percentage, and even all your Wi-Fi names." | E1 | 16.700–19.060 |
| all your Wi-Fi names | "your battery percentage, and even all your Wi-Fi names." | E1 | 16.700–19.060 |
| skip a video (calculation) | "you'll skip a video or like a video." | E1 | 24.920–26.800 |
| like a video (calculation) | "you'll skip a video or like a video." | E1 | 24.920–26.800 |
| predicted age group | "There's also a section called predicted age group." | E1 | 26.920–28.820 |
| AI models activate right on your phone | "These AI models activate right on your phone." | E1 | 28.820–30.740 |
| fell asleep (scrolling in bed) | "And if you keep scrolling in bed, they'll know you fell asleep." | E1 | 30.860–33.000 |

### Ethan E2 — DgNNWF7s8wp (50 s)

| Name (verbatim) | Exact quote context | Reel | Timestamp (s) |
|---|---|---|---|
| 52 different AI models | "I found 52 different AI models that they have running on your phone." | E2 | 3.840–6.780 |
| motion sensors | "One model uses motion sensors to see if you're lying down, walking, or even if you're right handed or left handed." | E2 | 6.940–12.600 |
| lying down | "One model uses motion sensors to see if you're lying down, walking, or even if you're right handed or left handed." | E2 | 6.940–12.600 |
| walking | "One model uses motion sensors to see if you're lying down, walking, or even if you're right handed or left handed." | E2 | 6.940–12.600 |
| right handed or left handed | "One model uses motion sensors to see if you're lying down, walking, or even if you're right handed or left handed." | E2 | 6.940–12.600 |
| 57 possible inputs | "Their AI model tracks 57 possible inputs, including how hot your phone is, your battery level, and even the Wi-Fi networks around you." | E2 | 12.780–19.560 |
| how hot your phone is | "Their AI model tracks 57 possible inputs, including how hot your phone is, your battery level, and even the Wi-Fi networks around you." | E2 | 12.780–19.560 |
| battery level | "Their AI model tracks 57 possible inputs, including how hot your phone is, your battery level, and even the Wi-Fi networks around you." | E2 | 12.780–19.560 |
| the Wi-Fi networks around you | "Their AI model tracks 57 possible inputs, including how hot your phone is, your battery level, and even the Wi-Fi networks around you." | E2 | 12.780–19.560 |
| typing a message (tracked) | "Even if you start typing a message and then delete it, even that gets tracked." | E2 | 19.620–23.180 |
| delete it (tracked) | "Even if you start typing a message and then delete it, even that gets tracked." | E2 | 19.620–23.180 |
| for you page (changes) | "So when you almost send a thirsty text to someone, even that changes your for you page." | E2 | 23.420–27.060 |
| skip a video (calculation) | "TikTok gets all this information to calculate whether or not you'll skip a video or like a video." | E2 | 27.060–32.000 |
| like a video (calculation) | "TikTok gets all this information to calculate whether or not you'll skip a video or like a video." | E2 | 27.060–32.000 |
| predicted age group | "Their code also has a section called predicted age group." + "I didn't make these names up." | E2 | 32.160–35.700 |
| something to classify your age group | "They also have something to classify your age group." | E2 | 35.820–38.120 |
| AI models activate right on your phone | "These AI models activate right on your phone." | E2 | 38.260–40.300 |
| fell asleep (scrolling in bed) | "And if you keep scrolling in bed, they'll know you fell asleep because of a tool they have called enhanced drowsy." | E2 | 40.480–45.020 |
| enhanced drowsy | "And if you keep scrolling in bed, they'll know you fell asleep because of a tool they have called enhanced drowsy." | E2 | 40.480–45.020 |

### Ayo — @ayoships 7703977615165541663 (88.7 s, pre-existing final transcript)

| Name (verbatim) | Exact quote context | Reel | Timestamp (s, coarse segment) |
|---|---|---|---|
| over 25 AI models | "they have over 25 AI models running on your phone" | Ayo | 0.000–29.980 |
| recommend scores | "TikTok servers have already labeled it with something called recommend scores." | Ayo | 0.000–29.980 |
| skip a video (recommend-score outcome) | "how likely you are to skip a video, finish it, like it, open the comments, or follow the creator" | Ayo | 0.000–29.980 |
| finish it (recommend-score outcome) | "how likely you are to skip a video, finish it, like it, open the comments, or follow the creator" | Ayo | 0.000–29.980 |
| like it (recommend-score outcome) | "how likely you are to skip a video, finish it, like it, open the comments, or follow the creator" | Ayo | 0.000–29.980 |
| open the comments (recommend-score outcome) | "how likely you are to skip a video, finish it, like it, open the comments, or follow the creator" | Ayo | 0.000–29.980 |
| follow the creator (recommend-score outcome) | "how likely you are to skip a video, finish it, like it, open the comments, or follow the creator" | Ayo | 0.000–29.980 |
| on-device models / state models | "Some of these models work out what state you're in." | Ayo | 0.000–29.980 |
| gyroscope | "one reads your gyroscope and motion sensors to tell if you're walking, lying down, or in a car" | Ayo | 0.000–57.940 |
| motion sensors | "one reads your gyroscope and motion sensors to tell if you're walking, lying down, or in a car" | Ayo | 29.980–57.940 |
| walking | "to tell if you're walking, lying down, or in a car" | Ayo | 29.980–57.940 |
| lying down | "to tell if you're walking, lying down, or in a car" | Ayo | 29.980–57.940 |
| in a car | "to tell if you're walking, lying down, or in a car" | Ayo | 29.980–57.940 |
| battery percentage | "along with your battery percentage, whether you're charging your phone, your screen brightness, whether you're on mute, and over 50 other variables" | Ayo | 29.980–57.940 |
| whether you're charging your phone | "along with your battery percentage, whether you're charging your phone, your screen brightness, whether you're on mute, and over 50 other variables" | Ayo | 29.980–57.940 |
| screen brightness | "along with your battery percentage, whether you're charging your phone, your screen brightness, whether you're on mute, and over 50 other variables" | Ayo | 29.980–57.940 |
| whether you're on mute | "along with your battery percentage, whether you're charging your phone, your screen brightness, whether you're on mute, and over 50 other variables" | Ayo | 29.980–57.940 |
| over 50 other variables | "along with your battery percentage, whether you're charging your phone, your screen brightness, whether you're on mute, and over 50 other variables" | Ayo | 29.980–57.940 |
| message you type but change your mind on sending | "even a message you type but change your mind on sending is still collected by TikTok" | Ayo | 29.980–57.940 |
| model that predicts if you'll skip the rest of your loaded videos | "There's a model constantly running that predicts if you'll skip the rest of your loaded videos." | Ayo | 57.940–86.540 |
| emergency batch of videos | "your phone requests an emergency batch of videos to get your attention back" | Ayo | 57.940–86.540 |
| lost focus | "TikTok marks you as having lost focus" | Ayo | 57.940–86.540 |
| live video pushed into feed (last resort) | "as a last resort, push a live video into your feed" | Ayo | 57.940–86.540 |
| dozed off (model) | "One model's job is to even tell if you dozed off based on how long you haven't touched the screen and whether you're lying down." | Ayo | 57.940–86.540 |
| how long you haven't touched the screen | "based on how long you haven't touched the screen and whether you're lying down" | Ayo | 57.940–86.540 |
| lying down (doze-model input) | "based on how long you haven't touched the screen and whether you're lying down" | Ayo | 57.940–86.540 |
| predict when you'll open the app next | "There's even one that can predict when you'll open the app next" | Ayo | 57.940–86.540 |
| TikTok start in the background | "so that TikTok can start in the background and be ready for you" | Ayo | 57.940–86.540 |

## 4. Prior-art discrepancy audit

Prior summary claims attributed to Ethan, checked against the actual audio of both reels:

| Prior claim | In audio? | What the audio actually says |
|---|---|---|
| `ActivityPrediction` | **NOT spoken** in E1 or E2 | Only descriptive: "One model uses motion sensors to see if you're lying down, walking…" No class name. |
| `HandednessPrediction` | **NOT spoken** | Only "right-handed or left-handed" / "right handed or left handed" as a motion-model output. |
| `TypingTracker` | **NOT spoken** | E2 only, descriptive: "Even if you start typing a message and then delete it, even that gets tracked." Absent from E1 entirely. |
| `SmartIdleDetectionServiceImpl` | **NOT spoken** | No idle-detection service named in either reel. Nearest claim is the fell-asleep line (E1) / "enhanced drowsy" tool (E2). |
| `predicted_age_group` | Spoken as words, **not** as a code identifier | "a section called predicted age group" (E1 26.920–28.820; E2 32.160–34.620, plus "I didn't make these names up."). Underscore/casing unverifiable from audio. E2 adds a separate descriptive claim: "something to classify your age group." |
| 52 engines | Number yes, **"engines" no** | "52 different AI models" in both reels (E1 4.080–6.060; E2 3.840–6.780). The word "engines" never occurs. |
| 57 inputs | **Yes, verbatim** | "57 possible inputs" in both reels (E1 12.660–15.060; E2 12.780–17.380). |
| Wi-Fi SSID/BSSID | **NOT spoken** | E1: "all your Wi-Fi names" (16.700–19.060). E2: "the Wi-Fi networks around you" (17.380–19.560). Neither "SSID" nor "BSSID" occurs; E1's "names" is the closest to SSID, E2's phrasing implies nearby-network scanning, but neither term is his. |
| `enhance_drowsy` pause autoplay | Partially / **mostly not** | E2 only: "a tool they have called enhanced drowsy" (43.560–45.020) — heard as "enhanced", not "enhance", and spelling is ASR. **No pause-autoplay (or any autoplay) claim in either reel.** The claimed function is only "they'll know you fell asleep." E1 has the fell-asleep claim with no tool name at all. |

Additional discrepancies / cross-checks:

1. **Model count conflict between reporters:** Ethan says 52 AI models (both reels);
   Ayo says "over 25 AI models". Both cannot be the same count of the same thing without
   a definitional difference neither states.
2. **Input count near-match, different framing:** Ethan "57 possible inputs" (tracked by
   the models) vs Ayo "over 50 other variables" sent "with every request for a new batch
   of videos" on top of battery/charging/brightness/mute. Similar magnitude, different
   claimed mechanism (model inputs vs per-request payload).
3. **Typing claim present in both reporters but with different scope:** Ethan E2
   (typing + deleting a message "gets tracked", changes For You page) vs Ayo (typed but
   unsent message "still collected"). E1 omits it.
4. **Sleep claim, three different mechanisms:** Ethan E1 unnamed ("keep scrolling in bed,
   they'll know you fell asleep"), Ethan E2 named tool ("enhanced drowsy"), Ayo unnamed
   model with stated inputs (time since screen touch + lying down). Only Ayo states inputs.
5. **Handedness and phone temperature are Ethan-only;** gyroscope, in-a-car state,
   charging, brightness, mute, recommend scores, emergency batch, lost focus, live push,
   and next-open prediction are Ayo-only. Overlap is: motion-based lying/walking,
   battery, skip/like prediction, typed-unsent-message, fell-asleep/dozed-off.
6. **"I didn't make these names up" (E2 34.700–35.700)** immediately follows "predicted
   age group" — the only place Ethan asserts a name is from the code. No such assertion
   accompanies "enhanced drowsy" ("a tool they have called…").
7. Nothing in either Ethan reel mentions: SSID, BSSID, engines, autoplay, pausing,
   idle detection, activity/hand-edness/typing class names, gyroscope, charging,
   brightness, mute, recommend scores, emergency batches, or next-open prediction.
   (Audio-only; on-screen text not checked — see caveat 2.)

## 5. Full transcripts (final grade, verbatim ASR)

### E1 — DgbZHEEyivm
```
[0.000 - 1.940] TikTok knows if you're lying in bed right now
[1.940 - 4.040] and I reverse engineered its code to prove it to you.
[4.080 - 6.060] I found 52 different AI models that they have
[6.060 - 6.900] running on your phone.
[7.040 - 10.020] One model uses motion sensors to see if you're lying down,
[10.340 - 12.460] walking, or even if you're right-handed or left-handed.
[12.660 - 15.060] Their AI models track 57 possible inputs,
[15.160 - 16.540] including how hot your phone is,
[16.700 - 19.060] your battery percentage, and even all your Wi-Fi names.
[19.280 - 20.480] I'm a software engineer at Big Tech
[20.480 - 22.160] and I know exactly why they do this.
[22.240 - 23.560] TikTok gets all this information
[23.560 - 24.920] to calculate to whether or not
[24.920 - 26.800] you'll skip a video or like a video.
[26.920 - 28.820] There's also a section called predicted age group.
[28.820 - 30.740] These AI models activate right on your phone.
[30.860 - 31.960] And if you keep scrolling in bed,
[32.220 - 33.000] they'll know you fell asleep.
[33.160 - 35.120] Send this to your friend who can't stop doom-scrolling.
[35.240 - 36.860] This is Unpacking with Ethan, Felford.
```

### E2 — DgNNWF7s8wp
```
[0.000 - 3.700] I reverse engineered TikTok to find out what makes their algorithm so addicting.
[3.840 - 6.780] I found 52 different AI models that they have running on your phone.
[6.940 - 11.760] One model uses motion sensors to see if you're lying down, walking, or even if you're right
[11.760 - 12.600] handed or left handed.
[12.780 - 17.380] Their AI model tracks 57 possible inputs, including how hot your phone is, your battery
[17.380 - 19.560] level, and even the Wi-Fi networks around you.
[19.620 - 23.180] Even if you start typing a message and then delete it, even that gets tracked.
[23.420 - 26.640] So when you almost send a thirsty text to someone, even that changes your for
[26.640 - 27.060] you page.
[27.060 - 31.600] TikTok gets all this information to calculate whether or not you'll skip a video or like
[31.600 - 32.000] a video.
[32.160 - 34.620] Their code also has a section called predicted age group.
[34.700 - 35.700] I didn't make these names up.
[35.820 - 38.120] They also have something to classify your age group.
[38.260 - 40.300] These AI models activate right on your phone.
[40.480 - 43.560] And if you keep scrolling in bed, they'll know you fell asleep because of a tool they
[43.560 - 45.020] have called enhanced drowsy.
[45.140 - 46.860] Send this to your friend who doomscrolls on TikTok.
[47.160 - 50.100] There's a lot more to cover, so follow and I will post a part too.
```

### Ayo — pre-existing (not re-transcribed)
Full text in `ayo-transcript-copy.txt` alongside this report; segments quoted in §3.
