import cv2
import serial
import time
import numpy as np
import os

# === 1. FILE CHECK ===
MODEL_FILE = "res10_300x300_ssd_iter_140000_fp16.caffemodel"
CONFIG_FILE = "deploy.prototxt"

if not os.path.exists(MODEL_FILE) or not os.path.exists(CONFIG_FILE):
    print("❌ Model or config file missing!")
    print("Current directory:", os.getcwd())
    print("Files found:", os.listdir())
    exit()

# === 2. SERIAL CONFIG ===
SERIAL_PORT = '/dev/cu.usbmodem1201'  # Update if needed
BAUD_RATE = 9600

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
    print(f"✅ Connected to Arduino on {SERIAL_PORT}")
except Exception as e:
    print("⚠️ Serial connection failed:", e)
    ser = None

# === 3. LOAD DNN FACE DETECTOR ===
print("⏳ Loading DNN model...")
net = cv2.dnn.readNetFromCaffe(CONFIG_FILE, MODEL_FILE)
print("✅ Model loaded successfully")

# === 4. CAMERA SETUP ===
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cap.isOpened():
    print("❌ Camera not detected!")
    exit()

# === 5. CONTROL PARAMETERS ===
angle = 90
KP = 0.1
MIN_ANGLE, MAX_ANGLE = 30, 150
SEND_INTERVAL = 0.05
last_sent = 0
SMOOTHING_WINDOW = 5
history = []

print("🎥 Starting Face Tracking... (Press 'q' to quit)")

while True:
    ret, frame = cap.read()
    if not ret:
        print("⚠️ Camera frame not received.")
        break

    (h, w) = frame.shape[:2]
    frame_center = w // 2
    face_detected = False
    max_conf = 0
    best_box = None

    # --- Deep Learning Face Detection ---
    blob = cv2.dnn.blobFromImage(
        cv2.resize(frame, (300, 300)),
        1.0, (300, 300), (104.0, 177.0, 123.0)
    )
    net.setInput(blob)
    detections = net.forward()

    for i in range(0, detections.shape[2]):
        confidence = detections[0, 0, i, 2]
        if confidence > 0.7:
            box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
            (x1, y1, x2, y2) = box.astype("int")
            if confidence > max_conf:
                max_conf = confidence
                best_box = (x1, y1, x2, y2)

    if best_box is not None:
        face_detected = True
        (x1, y1, x2, y2) = best_box
        cx = (x1 + x2) // 2

        # Draw bounding box + label
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, f"Face ({max_conf:.2f})", (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # Smooth horizontal movement
        history.append(cx)
        if len(history) > SMOOTHING_WINDOW:
            history.pop(0)
        smooth_cx = int(np.mean(history))

        # --- PID-like control ---
        offset = smooth_cx - frame_center
        angle_adjust = -KP * offset
        angle += angle_adjust
        angle = max(MIN_ANGLE, min(MAX_ANGLE, angle))

        # Send to Arduino
        if ser and (time.time() - last_sent > SEND_INTERVAL):
            ser.write(f"{int(angle)}\n".encode())
            last_sent = time.time()
            print(f"➡️ Sent angle: {int(angle)}° | Offset: {offset}")

    else:
        history.clear()

    # Draw center line
    cv2.line(frame, (frame_center, 0), (frame_center, h), (255, 0, 0), 2)

    # Only show "No face detected" when really no face
    if not face_detected:
        cv2.putText(frame, "No face detected", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    cv2.imshow("Auto Face Tracker (DNN)", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# === 6. CLEANUP ===
cap.release()
cv2.destroyAllWindows()
if ser:
    ser.close()
print("✅ Program ended cleanly.")
