# Recovered request schema (classes4.dex, Square Wire protobuf)

Class names obfuscated, field names verbatim.

```
LX/064L;  feed request (~190 fields)
  pull_type: Integer
  real_time_client_info_v2: LX/06j2;
  realtime_client_info_v3: String
  gaid / idfa / openudid / cdid / ssaid
  city / province / carrier / mcc_mnc / os_boot_time

LX/06j2;  real_time_client_info_v2
  consumption_data, device_info, pitaya_info,
  publish_signal, query_info, rec_sys_signals, search_signal

LX/06Xe;  device_info (29 fields)
  app_ads_detect_rsp: LX/06a0;
  battery_pct: Double        battery_temperature: Double
  brightness: LX/06RR;       camera_status: Integer
  cpu_usage: Double          gpu_usage: Double
  dark_mode: Integer         data_save_mode: Boolean
  font_scale: Double         har_predict: LX/06TX;
  is_charge: Boolean         is_rtl: Boolean
  keyboard_languages: List   lite_mode: Boolean
  low_power_mode: Boolean    mem_avail: Double
  net_connect_type: Integer  net_quality_level: Integer
  ohr_predict: LX/06T6;      play_time_predict: LX/06t1;
  screen_dip/dpi/height/resolution/width: String
  screen_rating: Integer     stream_music_volume: Double
  thermals_state: Integer

LX/06TX;  har_predict
  by_car_percent: Double     lie_down_percent: Double
  static_percent: Double     walking_percent: Double

LX/06T6;  ohr_predict (handedness)
  confidence: Double  hand: Integer
  left_percent: Double  right_percent: Double

LX/06t1;  play_time_predict
  task0_gt2s: Double  task1_gt8s: Double  task2_gt12s: Double

LX/06RR;  brightness
  env_light: Double  screen_auto_mode: Integer  screen_brightness: Double

LX/06a0;  app_ads_detect_rsp (installed-app detection)
  detect_status_bitmap_part1/2: Long
  install_status_bitmap_part1/2: Long
  version: Integer
```
