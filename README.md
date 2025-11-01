# Face Direction Tracker

Automatic face tracking system using computer vision and stepper motor control. Detects faces with OpenCV DNN and rotates camera to follow them.

## Components
- **Python Script** (`face_direction_tracker.py`) - Face detection and tracking
- **Arduino Code** (`face_direction.ino`) - Stepper motor control

## Hardware Required
- Arduino Uno/Nano
- 28BYJ-48 Stepper Motor + ULN2003 Driver
- USB Camera
- Jumper wires

### Wiring
```
ULN2003 → Arduino
IN1 → Pin 8
IN2 → Pin 9  
IN3 → Pin 10
IN4 → Pin 11
VCC → 5V
GND → GND
```

## Setup

### 1. Install Python Dependencies
```bash
pip install opencv-python pyserial numpy
```

### 2. Arduino Setup
1. Upload `face_direction.ino` to Arduino
2. Note the serial port (e.g., `/dev/cu.usbmodem1201`)

### 3. Configure Serial Port
Update line 18 in `face_direction_tracker.py`:
```python
SERIAL_PORT = '/dev/cu.usbmodem1201'  # Your Arduino port
```

## Usage
1. Connect hardware and upload Arduino code
2. Run: `python face_direction_tracker.py`
3. Camera window opens - motor follows detected faces
4. Press 'q' to quit

## Troubleshooting
- **No camera**: Try different camera index (0, 1, 2...)
- **Serial error**: Check port name and Arduino connection
- **No movement**: Verify wiring and power supply

## Files
- `face_direction_tracker.py` - Main tracking script
- `face_direction.ino` - Arduino motor control
- `deploy.prototxt` + `res10_300x300_ssd_iter_140000_fp16.caffemodel` - Face detection model
