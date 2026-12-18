#!/usr/bin/env python3
"""Deterministic infographic render. Text exact, no image model."""
from PIL import Image, ImageDraw, ImageFont
import textwrap

W = 1280
M = 64            # page margin
PAD = 36          # card padding
BG = (17, 17, 18)
CARD = (24, 24, 25)
BORDER = (52, 52, 54)
INK = (240, 234, 222)
MUTED = (168, 162, 150)
EMBER = (222, 105, 7)
TEAL = (93, 188, 195)

SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

def F(path, size): return ImageFont.truetype(path, size)

title_f = F(SANS_B, 62)
sub_f = F(SANS_B, 34)
head_f = F(SANS_B, 27)
body_f = F(SANS, 29)
body_b = F(SANS_B, 29)
mono_f = F(MONO, 22)
mono_s = F(MONO, 20)
small_f = F(SANS, 24)

# blocks: (kind, payload)
# kinds: head, body, bold, mono, rows(list of str), glossary(list of (k,v)), claims(list of (label,tag,note)), chips
SECTIONS = [
 ("1. METHOD", [
   ("bold", "7,215,893 strings across 624 entries."),
   ("body", "280 split APKs, 62 dex files, 598 native libraries, 979 MB scanned."),
   ("mono", "dex string-table parse, Wire protobuf class recovery, YARA, grep re-derivation of 8 anchors"),
 ]),
 ("2. SENSOR INPUTS", [
   ("body", "Motion sensors track tilt and shaking. Step counter, last touch spot, time since last touch."),
   ("bold", "No permission pop-up, nothing to refuse."),
   ("body", "Sampling about 50 Hz or 15 Hz depending on config, ring buffers of 64 to 128 samples."),
   ("mono", "bpea-har_get_sensor_accelerometer / gyroscope / linear_acceleration. No ACTIVITY_RECOGNITION permission in manifest."),
 ]),
 ("3. REQUEST SCHEMA", [
   ("chips", ["Still", "Walking", "Lying down", "In a car"]),
   ("mono", "feed request (~190 fields)\n  real_time_client_info_v2\n    device_info (29 fields)\n      har_predict: static / walking / lie_down / by_car _percent (Double)\n      play_time_predict: watch past 2s / 8s / 12s\n      ohr_predict: which hand, left_percent / right_percent\n      battery, charging, brightness, room light, volume, thermals\n      app_ads_detect_rsp: installed-app detection bitmaps"),
 ]),
 ("4. FIELD DEFINITIONS", [
   ("glossary", [
     ("lie_down_percent", "chance you are lying down"),
     ("walking_percent", "chance you are walking"),
     ("static_percent", "chance you are still"),
     ("by_car_percent", "chance you are in a car"),
     ("har_predict", "the bundle holding those four chances"),
     ("play_time_predict", "chance you watch past 2, 8, 12 seconds"),
     ("ohr_predict", "which hand holds the phone, left vs right"),
     ("enhance_drowsy", "sleepy state, pauses video preload"),
     ("kairos_casper_next_open_predict", "when you will open the app next"),
     ("real_time_client_info_v2", "the live bundle sent with video requests"),
     ("device_info", "29 device details inside that bundle"),
     ("battery_pct / is_charge", "battery level, plugged in or not"),
     ("brightness.env_light", "how bright the room is"),
     ("stream_music_volume", "your volume level"),
     ("thermals_state", "how hot the phone is running"),
     ("app_ads_detect_rsp", "which other apps are installed"),
     ("enable_har_predict", "TikTok's server switch for the lie-down guess"),
     ("lost_focus", "signal that your attention drifted"),
     ("raw_keyword", "typed text string, found once, no references"),
     ("rec_skip / rec_finish", "server scores: will you skip or finish"),
     ("gender_probability", "estimated gender, destination unknown"),
     ("predicted_age_group", "estimated age bracket"),
     ("smart_har_ml", "server config key for the activity model"),
   ]),
 ]),
 ("5. OTHER PREDICTIONS", [
   ("rows", [
     "Getting sleepy: enhance_drowsy state machine, confirmed effect is pausing video preload",
     "When you open the app next: kairos_casper_next_open_predict, grades itself against what you do",
     "Age group and gender probability classifiers present",
     "Per-video skip / finish / like / comment / follow scores: computed on TikTok servers, cached on your phone",
   ]),
 ]),
 ("6. SERVER GATES AND MODEL DELIVERY", [
   ("body", "Every feature sits behind a server-side experiment gate. No toggle in your settings. New models push to your phone without an app update."),
   ("mono", "enable_har_predict, enable_play_time_predict, kairos_service_enable, enable_pitaya_lost_focus. Gate defaults unknown."),
   ("body", "Only 13 models ship in the app: 2 face, 11 document scanning. The rest arrive later via Pitaya, roughly 70 tasks."),
   ("mono", "libbytenn, libAndroidPitayaCore, LiteRT. HAR model is fetched at runtime: PitayaML scene har_service_android, fed raw accelerometer/gyroscope data. Not an OS activity API."),
 ]),
 ("7. OTHER CODE PRESENT", [
   ("rows", [
     "Clipboard access code present, purpose unknown",
     "Wi-Fi network name and router ID code present",
     "Lost-focus signal behind a switch",
     "52 code archives disguised as .so library files, 95.6 MB",
     "10 unreadable custom containers, 29.3 MB, contents unknown",
     "11 scanning models hidden under a ringtone file extension",
     "Screen-capture detection, local network, NFC, biometric permissions declared",
   ]),
   ("mono", "ClipboardManager, WifiInfo.getBSSID/getMacAddress, last_touch_x/y, timeout_in_seconds_when_no_touch"),
 ]),
 ("8. CLAIM CHECK", [
   ("claims", [
     ("Lie-down detector", "VERIFIED", "in code"),
     ("50+ variables per batch", "UNDERSTATED", "about 190 fields"),
     ("25+ on-device models", "UNVERIFIED", "13 ship; 140+ referenced"),
     ("52 on-device models", "UNVERIFIED", "counting rule unstated"),
     ("Emergency batch on skip", "NOT FOUND", "in 979 MB"),
     ("Unsent typed text shapes feed", "UNVERIFIED", "one string, zero references"),
     ("Background start before you open", "UNPROVEN", ""),
   ]),
 ]),
 ("9. UNRESOLVED", [
   ("body", "Whether lying down changes which videos you see. Whether it is on for your account. iPhone version not checked; all of this is Android."),
 ]),
]

INNER = W - 2 * M - 2 * PAD

def wrap(draw, text, font, width):
    lines = []
    for para in text.split("\n"):
        if not para:
            lines.append(""); continue
        cur = ""
        for word in para.split(" "):
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=font) <= width or not cur:
                cur = trial
            else:
                lines.append(cur); cur = word
        lines.append(cur)
    return lines

def block_h(draw, kind, payload):
    if kind in ("body", "bold"):
        return len(wrap(draw, payload, body_f, INNER)) * 40 + 10
    if kind == "mono":
        return len(wrap(draw, payload, mono_f, INNER)) * 31 + 16
    if kind == "chips":
        return 64 + 18
    if kind == "rows":
        return sum(len(wrap(draw, r, body_f, INNER)) * 40 + 18 for r in payload)
    if kind == "glossary":
        return len(payload) * 44
    if kind == "claims":
        return len(payload) * 52
    raise ValueError(kind)

# measure
probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
y = 56
y += 84 + 52 + 40 + 36  # title, sub, mono, gap
for head, blocks in SECTIONS:
    y += PAD + 44 + 18
    for kind, payload in blocks:
        y += block_h(probe, kind, payload)
    y += PAD - 10 + 28
y += 44 + 56
H = y

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

y = 56
d.rectangle([M, y, M + 72, y + 4], fill=EMBER); y += 28
d.text((M, y), "TikTok activity prediction", font=title_f, fill=INK); y += 84
d.text((M, y), "Reverse-engineering findings, Android 47.9.3", font=sub_f, fill=TEAL); y += 56
d.text((M, y), "com.zhiliaoapp.musically, 443,404,470 bytes, sha256 36d59cd3...c5349c48, static only, not installed", font=mono_s, fill=MUTED); y += 52

for head, blocks in SECTIONS:
    card_h = PAD + 44 + 18 + sum(block_h(d, k, p) for k, p in blocks) + PAD - 10
    d.rounded_rectangle([M, y, W - M, y + card_h], radius=18, fill=CARD, outline=BORDER, width=2)
    cy = y + PAD
    d.text((M + PAD, cy), head, font=head_f, fill=TEAL); cy += 40
    d.rectangle([M + PAD, cy, M + PAD + 48, cy + 3], fill=EMBER); cy += 22
    for kind, payload in blocks:
        if kind in ("body", "bold"):
            f = body_b if kind == "bold" else body_f
            for line in wrap(d, payload, f, INNER):
                d.text((M + PAD, cy), line, font=f, fill=INK); cy += 40
            cy += 10
        elif kind == "mono":
            cy += 6
            for line in wrap(d, payload, mono_f, INNER):
                d.text((M + PAD, cy), line, font=mono_f, fill=MUTED); cy += 31
            cy += 10
        elif kind == "chips":
            cw = (INNER - 3 * 16) // 4
            for i, label in enumerate(payload):
                x = M + PAD + i * (cw + 16)
                hot = label == "Lying down"
                d.rounded_rectangle([x, cy, x + cw, cy + 64], radius=12,
                                    outline=EMBER if hot else BORDER, width=2)
                tw = d.textlength(label, font=body_f)
                d.text((x + (cw - tw) / 2, cy + 14), label, font=body_f,
                       fill=EMBER if hot else INK)
            cy += 64 + 18
        elif kind == "rows":
            for i, r in enumerate(payload):
                for line in wrap(d, r, body_f, INNER):
                    d.text((M + PAD, cy), line, font=body_f, fill=INK); cy += 40
                cy += 8
                if i < len(payload) - 1:
                    d.line([M + PAD, cy, W - M - PAD, cy], fill=BORDER, width=1)
                    cy += 10
        elif kind == "glossary":
            for i, (k, v) in enumerate(payload):
                d.text((M + PAD, cy), k, font=mono_f, fill=TEAL)
                d.text((M + PAD + 520, cy - 3), v, font=small_f, fill=INK)
                cy += 34
                if i < len(payload) - 1:
                    d.line([M + PAD, cy, W - M - PAD, cy], fill=BORDER, width=1)
                cy += 10
        elif kind == "claims":
            for i, (label, tag, note) in enumerate(payload):
                d.text((M + PAD, cy), label, font=body_f, fill=INK)
                tx = M + PAD + 520
                tw = d.textlength(tag, font=mono_s) + 28
                hot = tag == "VERIFIED"
                d.rounded_rectangle([tx, cy + 2, tx + tw, cy + 38], radius=9,
                                    outline=EMBER if hot else BORDER, width=2)
                d.text((tx + 14, cy + 7), tag, font=mono_s, fill=EMBER if hot else MUTED)
                if note:
                    d.text((tx + tw + 24, cy), note, font=body_f, fill=MUTED)
                cy += 42
                if i < len(payload) - 1:
                    d.line([M + PAD, cy, W - M - PAD, cy], fill=BORDER, width=1)
                cy += 10
    y += card_h + 28

d.text((M, y), "Static analysis of the shipped app. Schema presence is not proof a field fires for you.", font=small_f, fill=MUTED)

out = "/home/hatch/workspace/tiktok-har-re/infographic-v6.png"
img.save(out)
print(out, img.size)
