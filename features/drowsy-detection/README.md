# Drowsy detection

## In plain terms

The app can decide you are falling asleep while watching. It combines
the lie-down estimate with how long it has been since you touched the
screen.

## The code

A state machine named `enhance_drowsy`, with a confirmation counter
(`enhance_drowsy_confirm_count`) so one odd reading does not trigger
it, and a matching `enhance_awake` state. It lives in
`SmartIdleDetectionServiceImpl`.

## What it means for you

The one effect we could confirm is harmless-sounding: when the app
thinks you are dozing, it stops preloading upcoming videos, which
saves battery and data. Whether drowsiness also changes what you are
shown, for example gentler or more stimulating content, is unknown.
The signal exists; its full use is server-side.

## Proof

`enhance_drowsy` is string index 44555 in `classes6.dex`. Verifier in
repo root, `scripts/verify.py`.
