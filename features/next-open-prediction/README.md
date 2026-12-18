# When will you open the app next?

## In plain terms

The app predicts when you will next open TikTok, and grades its own
predictions against what you actually do.

## The code

A model named `kairos_casper_next_open_predict`. Kairos is TikTok's
lifecycle/push system. The code contains a `bg_predict` / `fg_truth`
pair: a prediction made in the background, later compared with the
foreground truth of when you really opened the app. Accuracy reporters
upload how well it did. There are also `keep_warm` jobs, which keep
parts of the app ready.

## What it means for you

Knowing when you are likely to return lets an app time notifications
for the moment you are most likely to act on them, and have content
ready the instant you arrive. One viral claim said TikTok starts
itself in the background before you open it. We found the prediction
and the keep-warm jobs; the background-start claim itself is unproven.

## Proof

`kairos_casper_next_open_predict` is string index 58861 in
`classes14.dex`. Gate: `kairos_service_enable`.
