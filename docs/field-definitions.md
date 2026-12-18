# Field definitions

| Variable | Meaning |
|---|---|
| `lie_down_percent` | chance you are lying down |
| `walking_percent` | chance you are walking |
| `static_percent` | chance you are still |
| `by_car_percent` | chance you are in a car |
| `har_predict` | bundle holding those four chances |
| `play_time_predict` | chance you watch past 2, 8, 12 seconds |
| `ohr_predict` | which hand holds the phone, left vs right |
| `enhance_drowsy` | sleepy state, pauses video preload |
| `kairos_casper_next_open_predict` | when you will open the app next |
| `real_time_client_info_v2` | live bundle sent with video requests |
| `device_info` | 29 device details inside that bundle |
| `battery_pct / is_charge` | battery level, plugged in or not |
| `brightness.env_light` | how bright the room is |
| `stream_music_volume` | your volume level |
| `thermals_state` | how hot the phone is running |
| `app_ads_detect_rsp` | which other apps are installed (bitmap) |
| `enable_har_predict` | server switch for the lie-down guess |
| `lost_focus` | signal that attention drifted |
| `raw_keyword` | typed-text string, found once, no references |
| `rec_skip / rec_finish` | server scores: will you skip or finish |
| `gender_probability` | estimated gender, destination unknown |
| `predicted_age_group` | estimated age bracket |
| `smart_har_ml` | server config key for the activity model |
