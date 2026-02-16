import cv2
import camsApi
import numpy as np
import time
import subprocess

# Check if v4l2loopback is loaded
try:
    subprocess.run("lsmod | grep v4l2loopback", shell=True, check=True)
except subprocess.CalledProcessError:
    print("v4l2loopback module not loaded. Run: sudo modprobe v4l2loopback")
    exit(1)

# Initialize the Mars camera
camera = camsApi.Camera(debug=True)

# Select camera index 1 (Mars camera) instead of 0 (integrated webcam)
# This requires modifying camsApi.py line ~1164:
# self.campointer = camera_list[1]  # Select Mars camera instead of integrated webcam

# Set camera resolution - adjust based on your needs
camera.set_camera_resolution(4096, 2160, img_channels=3)

# Set camera properties
camera.property("AcquisitionFrameRate", 30)
camera.property("TriggerMode", "On")
camera.property("TriggerSource", "Software")
camera.property("TriggerSelector", "FrameStart")
camera.property("AcquisitionMode", "Continuous")

# Activate the camera
camera.activate()

# Configure exposure
camera.property("ExposureAuto", "Off")
camera.property("ExposureTime", 30000)  # Adjust as needed

# Create v4l2loopback output
# v4l2sink = cv2.VideoWriter(
#     'appsrc ! videoconvert ! video/x-raw,format=I420 ! v4l2sink device=/dev/video10',
#     cv2.CAP_GSTREAMER, 0, 30, (4096, 2160)
# )

v4l2sink = cv2.VideoWriter(
    'appsrc ! videoconvert ! videoscale ! video/x-raw,format=I420 ! v4l2sink device=/dev/video10',
    cv2.CAP_GSTREAMER, 0, 30, (4096, 2160)
)

if not v4l2sink.isOpened():
    print("Failed to open v4l2sink")
    exit(1)

print("Streaming Mars camera to /dev/video10")
try:
    while True:
        # Grab frame from Mars camera
        frame = camera.grab_image()
        if frame is not None:
            # Resize if needed for performance
            # frame = cv2.resize(frame, (1920, 1080))
            
            # Write to v4l2loopback device
            v4l2sink.write(frame)
        else:
            print("Failed to grab frame")
            time.sleep(0.1)
except KeyboardInterrupt:
    print("Stopping camera stream")
finally:
    camera.deactivate()
    v4l2sink.release()
