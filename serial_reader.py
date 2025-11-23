# serial_reader.py
import serial
import time
import requests
import csv
import os
from datetime import datetime

SERIAL_PORT = "COM8"   # <- CHANGE THIS to your Arduino port (e.g., COM3)
BAUD = 115200
SERVER_URL = "http://127.0.0.1:5000/report"  # Flask endpoint

LOG_CSV = "ultra_log.csv"
if not os.path.exists(LOG_CSV):
    with open(LOG_CSV, "w", newline='') as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "ms", "duration_us", "timeout", "distance_m", "status"])

def duration_to_distance(duration_us):
    if duration_us == 0:
        return None
    speed = 343.0  # m/s at room temp
    return (duration_us / 1e6) * speed / 2.0

def assess_status(distance, duration_us, recent_distances):
    # Simple heuristic:
    if distance is None:
        return "NO_ECHO"
    # Compare to running median; if deviates beyond threshold, flag as CHANGE
    if len(recent_distances) >= 5:
        med = sorted(recent_distances)[len(recent_distances)//2]
        if med > 0 and abs(distance - med)/med > 0.05:  # >5% change
            return "CHANGE"
    return "OK"

def main():
    ser = serial.Serial(SERIAL_PORT, BAUD, timeout=1)
    time.sleep(2)
    recent = []
    while True:
        try:
            line = ser.readline().decode('utf-8').strip()
            if not line:
                continue
            if line.startswith("ULTRASONIC_LOG_V1"):
                continue
            parts = line.split(",")
            if len(parts) < 3:
                continue
            ts_ms = int(parts[0])
            dur = int(parts[1])
            timeout_flag = int(parts[2])
            dist = duration_to_distance(dur) if dur != 0 else None
            if dist is not None:
                recent.append(dist)
                if len(recent) > 50:
                    recent.pop(0)
            status = assess_status(dist, dur, recent)
            with open(LOG_CSV, "a", newline='') as f:
                w = csv.writer(f)
                w.writerow([datetime.now().isoformat(), ts_ms, dur, timeout_flag, dist if dist else "", status])
            payload = {"timestamp": datetime.now().isoformat(), "duration_us": dur, "distance_m": dist, "status": status}
            try:
                requests.post(SERVER_URL, json=payload, timeout=0.5)
            except:
                pass
            print(payload)
        except Exception as e:
            print("Err:", e)
            time.sleep(0.5)

if __name__ == "__main__":
    main()
