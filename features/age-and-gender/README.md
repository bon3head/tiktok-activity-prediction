# Age and gender estimation

## In plain terms

The app contains classifiers that estimate your age group and gender,
whether or not you told TikTok either.

## The code

`predicted_age_group` and `gender_probability` appear in the app's
model taxonomy, alongside face detection and a face age-attribute
model that ships in the binary (`tt_face_attribute_age_v2.0.model`).

## What it means for you

Estimated demographics are valuable for ad targeting and content
ranking, and they apply to people who never filled in a profile. We
verified the classifiers exist. Where their output goes, and whether
it runs on your account, is unknown from the client.

## Proof

Taxonomy report: `reports/secondary/lane4-taxonomy/REPORT-LANE4.md`.
