# The lie-down detector

## In plain terms

TikTok can estimate whether you are lying down, walking, sitting still,
or in a car, using the motion sensors already in your phone. Each state
gets a percentage score, like "82% lying down". That score is built into
the request your phone sends every time it asks for more videos.

## The code

In the app's code, the score lives in a structure called `har_predict`
with four fields: `static_percent`, `walking_percent`,
`lie_down_percent`, `by_car_percent`. HAR stands for human activity
recognition.

The estimate comes from a small AI model. Your phone's accelerometer
and gyroscope report tilt and shaking; a service in the app
(`SmartHARServiceImpl`) feeds that raw movement data into a model
TikTok downloads to your phone after install (its internal name is
`har_service_android`). This is TikTok's own model, not a built-in
phone feature: we checked, and the app never calls the standard
Android activity-recognition service.

## What it means for you

- There is no permission pop-up for this. Motion sensors do not require
  your permission on Android, so there is nothing to refuse and no
  setting to turn off.
- TikTok controls whether it runs, from its servers, per group of
  users. You cannot see whether it is on for your account.
- We proved the detector exists and that its score is packaged into
  video requests. We could not prove whether lying down changes which
  videos you are shown. That decision happens on TikTok's servers,
  where no outsider can see it.

## Proof

`lie_down_percent` is string index 54532 in `classes4.dex` of TikTok
Android 47.9.3. Run `python3 scripts/verify.py <your copy of the app>`
from the repo root and it checks this and 20 other identifiers.
Full detail: `snippets/producer-chain.md`.
