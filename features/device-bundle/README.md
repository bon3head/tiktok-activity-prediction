# The device bundle

## In plain terms

Every time your phone asks TikTok for more videos, the request can
carry a bundle of about 190 details. Inside it, a 29-field device
report describes your phone and your situation at that moment.

## The code

The bundle is `real_time_client_info_v2`; the device report is
`device_info`. Fields include battery level and temperature, whether
you are charging, screen brightness, how bright the room is
(`brightness.env_light`), volume, how hot the phone is running
(`thermals_state`), CPU and GPU load, free memory, network type and
quality, keyboard languages, dark mode, low-power mode, font scale,
screen size, and the prediction structures covered in the other
feature folders. The wider request adds location city/province,
carrier, advertising IDs, and boot time.

## What it means for you

Individually these look like engineering telemetry. Together, sampled
with every batch of videos, they describe your context continuously:
in bed in a dark room with a dying battery is a different person, to a
ranking system, than walking outside at full charge. A viral video
claimed "50+ variables". The real number is roughly 190 fields, so
that claim understated it. Which fields actually populate for your
account is controlled server-side and unknown.

## Proof

`real_time_client_info_v2` is string index 60278 in `classes4.dex`.
Full field list: `snippets/request-schema.md`.
