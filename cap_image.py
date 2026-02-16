import cv2
import camsApi
# import numpy as np
import time
import os
from datetime import datetime

# Configuration
img_width = 4000
img_height = 3000
channels = 3
capture_interval = 60  # Interval in seconds (1 minute)
save_directory = "captured_images"  # Directory to save images

# Ensure the save directory exists
if not os.path.exists(save_directory):
    os.makedirs(save_directory)
    print(f"Created directory: {save_directory}")

# Setup camera
camera = camsApi.Camera(debug=True)
camera.set_camera_resolution(img_width, img_height, img_channels=3, centre_resolution=False)

# Set camera properties
print("Setting camera properties...")
target_framerate = 30
camera.property("AcquisitionFrameRate", target_framerate)
camera.property("DeviceTemperatureSelector", "Sensor")
camera.property("TriggerSource", "Software")
camera.property("TriggerSelector", "FrameStart")
camera.property("AcquisitionMode", "Continuous")
camera.property("TriggerMode", "On")
camera.activate()
camera.property("ExposureAuto", "off")
camera.property("ExposureTime", 65360)
camera.property("Brightness", 50)
camera.property("Gamma", 0.34)
print("Camera setup complete!")

# Get camera info
brand_name = camera.property("DeviceVendorName")
model_name = camera.property("DeviceModelName")
camera_name = camera.property("DeviceUserID")
sensor_width = camera.property("SensorWidth")
sensor_height = camera.property("SensorHeight")

print(f"Camera: {brand_name} {model_name} (ID: {camera_name})")
print(f"Resolution: {img_width}x{img_height}")
print(f"Sensor dimensions: {sensor_width}x{sensor_height}")
print(f"Capture interval: {capture_interval} seconds")
print(f"Images will be saved to: {save_directory}")

try:
    last_capture_time = 0
    print("Starting capture loop. Press Ctrl+C to stop.")
    
    while True:
        current_time = time.time()
        
        # Check if it's time to capture an image
        if current_time - last_capture_time >= capture_interval:
            # Get temperature for logging
            temp = camera.property("DeviceTemperature")
            
            # Capture image
            image = camera.grab_image()
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{save_directory}/{timestamp}_{brand_name}_{model_name}.jpg"
            
            # Add temperature info to the image
            cv2.putText(image, f'Temp {temp}c', (30, 30), cv2.FONT_HERSHEY_DUPLEX, 1, (0, 255, 0))
            cv2.putText(image, f'{timestamp}', (30, 80), cv2.FONT_HERSHEY_DUPLEX, 1, (0, 255, 0))
            
            # Save the image
            cv2.imwrite(filename, image)
            print(f"Image saved: {filename}")
            
            # Update last capture time
            last_capture_time = current_time
        
        # Small sleep to reduce CPU usage
        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nCapture stopped by user")
finally:
    # Clean up
    print("Deactivating camera...")
    camera.deactivate()
    print("Done!")