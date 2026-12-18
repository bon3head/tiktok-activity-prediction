# Which other apps you have

## In plain terms

The app can report which other apps are installed on your phone, from
a watchlist TikTok chooses. It does not send a list of names. It sends
a row of yes/no bits, and TikTok's server knows what each bit stands
for.

## The code

A field called `app_ads_detect_rsp` inside the device bundle, with
`detect_status_bitmap` and `install_status_bitmap` (two 64-bit numbers
each, so up to 128 watchlist slots) plus a `version` number saying
which edition of the watchlist the bits refer to. The name suggests
advertising relevance: competitor apps and shopping apps are the usual
targets for this kind of check, though the actual list is not readable
in the app.

## What it means for you

Which apps you have says a lot: banking, dating, health, rival social
apps. Android does not let TikTok list everything you have installed,
and we found no permission for that. This is a fixed watchlist check,
which needs no permission prompt. You cannot see the list or opt out
in settings.

## Proof

`app_ads_detect_rsp` is string index 39618 in `classes4.dex`;
`install_status_bitmap_part1` is index 52298.
