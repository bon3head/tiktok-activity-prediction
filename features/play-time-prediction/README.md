# Will you keep watching?

## In plain terms

Before a video plays, the app estimates the chance you will watch it
for more than 2 seconds, more than 8 seconds, and more than 12
seconds. Three separate guesses, made on your phone.

## The code

`play_time_predict` with fields `task0_gt2s`, `task1_gt8s`,
`task2_gt12s` (gt = greater than). It is part of the device bundle
sent with video requests, gated by `enable_play_time_predict`.

## What it means for you

Your phone is predicting your own attention span, per video, and
reporting the prediction. Predictions like this can be used to decide
what to load next, what to preload, and how the feed adapts when you
start skimming. The exact use is server-side and unknown.

## Proof

`play_time_predict` is string index 58928 in `classes4.dex`.
