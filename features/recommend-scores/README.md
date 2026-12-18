# The scores behind your feed

## In plain terms

For each video, TikTok's servers compute scores predicting whether
you will skip it, finish it, like, comment, share, or follow the
creator. Those scores travel down to your phone with the video and
are cached and logged there.

## The code

Keys named `rec_skip`, `rec_finish`, `rec_like_model_score`,
`rec_comment`, `rec_share`, `rec_follow`, and more, concentrated in
one dex file, plus a local database column storing `rec_finish`.

## What it means for you

A viral claim framed these as models running on your phone. They are
not: the evidence says server-computed, phone-cached. That distinction
matters for accuracy, but not much for privacy. Either way, a
prediction of your behavior exists for every video before you see it,
and your actual behavior is compared against it.

## Proof

Schema report: `reports/schema-lane/REPORT-SCHEMA.md`.
