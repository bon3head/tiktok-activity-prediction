import zipfile, io, re, json, os, hashlib
OUT="/home/hatch/workspace/tiktok-har-re/findings/secondary/lane4-taxonomy/work"
XAPK="/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk"
patterns={
"accel":["TYPE_ACCELEROMETER","accelerometer","Accelerometer"],
"gyro":["TYPE_GYROSCOPE","gyroscope","Gyroscope"],
"magnetometer":["TYPE_MAGNETIC_FIELD","magnetometer","magnetic_field"],
"light":["TYPE_LIGHT","ambient_light","light_sensor"],
"proximity":["TYPE_PROXIMITY","proximity"],
"pressure_barometer":["TYPE_PRESSURE","barometer","pressure_sensor"],
"step":["TYPE_STEP_COUNTER","TYPE_STEP_DETECTOR","step_counter","step_detector","ACTIVITY_RECOGNITION"],
"heart":["TYPE_HEART_RATE","TYPE_HEART_BEAT","heart_rate","BODY_SENSORS"],
"sensor_core":["SensorManager","getDefaultSensor","registerListener","SENSOR_DELAY","SensorEvent","Landroid/hardware/Sensor;","getSensorList"],
"sensor_fusion_extra":["TYPE_ROTATION_VECTOR","TYPE_GRAVITY","TYPE_LINEAR_ACCELERATION","TYPE_ORIENTATION","TYPE_SIGNIFICANT_MOTION","TYPE_TILT_DETECTOR","TYPE_POSE_6DOF","TYPE_STATIONARY_DETECT","TYPE_MOTION_DETECT","TYPE_LOW_LATENCY_OFFBODY_DETECT","TYPE_GAME_ROTATION_VECTOR","TYPE_GEOMAGNETIC_ROTATION_VECTOR","tilt_pitch","tilt_roll"],
"location_gps":["ACCESS_FINE_LOCATION","ACCESS_COARSE_LOCATION","FusedLocationProvider","LocationManager","GPS_PROVIDER","getLastKnownLocation","requestLocationUpdates","ACCESS_BACKGROUND_LOCATION","android.hardware.location.gps"],
"mic_audio":["RECORD_AUDIO","AudioRecord","MediaRecorder","MODIFY_AUDIO_SETTINGS"],
"camera":["CameraManager","Landroid/hardware/camera2","takePicture","FOREGROUND_SERVICE_CAMERA"],
"touch":["MotionEvent","onTouchEvent","VelocityTracker","idle_ms"],
"keyboard_ime":["InputMethodManager","KeyEvent","onKeyDown","SOFT_INPUT","typing","TypingTracker","typed_text","raw_keyword"],
"battery":["BatteryManager","ACTION_BATTERY_CHANGED","battery_pct","battery_status","BATTERY_PROPERTY","is_charging","charging"],
"brightness":["screen_brightness","SCREEN_BRIGHTNESS","brightness"],
"volume_mute":["getStreamVolume","STREAM_MUSIC","is_mute","volume_level","AudioManager","ringer_mode","is_silent"],
"headset":["is_headset","isWiredHeadsetOn","HEADSET_PLUG","AudioDeviceInfo","isBluetoothA2dpOn"],
"wifi":["WifiManager","getScanResults","WifiInfo","BSSID","SSID","ACCESS_WIFI_STATE","NEARBY_WIFI_DEVICES","ACCESS_LOCAL_NETWORK"],
"bluetooth":["BluetoothAdapter","BluetoothLeScanner","BLUETOOTH_SCAN","BLUETOOTH_CONNECT","startLeScan","BluetoothManager"],
"nfc_biometric_screen":["android.permission.NFC","USE_BIOMETRIC","USE_FINGERPRINT","DETECT_SCREEN_CAPTURE","DETECT_SCREEN_RECORDING","SYSTEM_ALERT_WINDOW","MANAGE_OWN_CALLS","HIGH_SAMPLING_RATE_SENSORS"],
"models_har":["SmartHARService","har_predict","har_status","lie_down","ActivityPrediction","com.ss.android.ugc.aweme.ml.impl.har"],
"models_drowsy_idle":["enhance_drowsy","SmartIdleDetectionServiceImpl","drowsy_state","SmartIdle"],
"models_playtime":["SmartPlaytimePredictServiceImpl","playtime_ml","SmartPlaytime"],
"models_kairos":["kairos_casper_next_open_predict","kairos","next_open_predict","prediction_minutes","cold_start_prob"],
"models_face_age":["predicted_age_group","age_group","face_age","gender_predict"],
"models_handedness":["HandednessPrediction","thumb_zone","handedness"],
"models_rec_server":["rec_skip","rec_finish","rec_like","rec_comment","rec_follow","rec_staytime"],
"models_pitaya_bytenn":["Pitaya","pitaya","ByteNN","bytenn","IByteNNSpi","ohr_cluster"],
}
# compile bytes regex alternation per group with named? simpler per term count via bytes.count (fast, C)
results={}  # term -> {dex:count}
samples={}
def scan_dex(label,data):
 for group,terms in patterns.items():
  for t in terms:
   c=data.count(t.encode())
   if c:
    results.setdefault(t,{})[label]=c
    # sample context first occurrence printable expansion
    if t not in samples:
     i=data.find(t.encode()); s=i
     while s>0 and 32<=data[s-1]<127 and i-s<80: s-=1
     e=i+len(t)
     while e<len(data) and 32<=data[e]<127 and e-i<160: e+=1
     samples[t]={"dex":label,"context":data[s:e].decode('ascii','replace')}
 del data

def scan_apk(label,path_or_bytes):
 if isinstance(path_or_bytes,bytes):
  z=zipfile.ZipFile(io.BytesIO(path_or_bytes))
 else:
  z=zipfile.ZipFile(path_or_bytes)
 dexes=[n for n in z.namelist() if n.endswith(".dex")]
 print(label,"dexes",dexes,flush=True)
 for n in sorted(dexes):
  data=z.read(n)
  print(" ",n,len(data),flush=True)
  scan_dex(f"{label}:{n}",data)
 return dexes

scan_apk("base",OUT+"/base.apk")
# df_a_dex extract to disk streaming
with zipfile.ZipFile(XAPK) as z:
 with z.open("df_a_dex.apk") as src, open(OUT+"/df_a_dex.apk","wb") as dst:
  while True:
   chunk=src.read(1<<20)
   if not chunk: break
   dst.write(chunk)
print("df_a_dex size",os.path.getsize(OUT+"/df_a_dex.apk"))
scan_apk("df_a_dex",OUT+"/df_a_dex.apk")
json.dump({"patterns":patterns,"counts":results,"samples":samples},open(OUT+"/dex-scan.json","w"),indent=1)
for group,terms in patterns.items():
 print("\n==",group)
 for t in terms:
  d=results.get(t,{})
  print(t,"total",sum(d.values()),"dexes",len(d),sorted(d.items())[:6],"sample",samples.get(t,{}).get("context","")[:140])
