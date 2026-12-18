# The switches you do not get

## In plain terms

Every prediction feature in this repo can be turned on or off by
TikTok, from its servers, for groups of users, without an app update
and without telling you. New AI models can be pushed to your phone the
same way.

## The code

Gate keys like `enable_har_predict`, `enable_play_time_predict`,
`kairos_service_enable`, and `enable_pitaya_lost_focus` sit in a config
structure the server fills in. Model delivery runs through a system
called Pitaya, which pushes model tasks to the phone after install.
Only 13 models ship inside the app (2 face, 11 document scanning);
140+ model names are referenced in code, and the rest arrive later.
We found no user-facing toggle for any of it.

## What it means for you

This is why "I checked the app and it does not do that" proves little,
in either direction. The capability ships to everyone; whether it runs
for you is a server decision that can change any day. It also means
the honest answer to "how many AI models run on my phone" is: it
depends on the counting rule and on what TikTok pushed this week.
Claims of 25+ or 52 are unverifiable as stated.

## Proof

`enable_har_predict` is string index 45438 in `classes4.dex`.
Gate list: `snippets/gates-and-delivery.md`.
