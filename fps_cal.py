import cv2
import camsApi
import numpy as np
import time

# want to create a function that sets the image width and then sets the offset according to what is left not being used
# I dont think you can just set any image width - I believe it needs to be divisible by 4??
# check this...

# TODO: With the latest additions, all you need to do is set the image and height.  Channels is now 3 by default and
#  you dont need to even set it. Ideally, you should select PAL or NTSC supported resolutions
#  others work, but its a bit hit and miss - your frame width and heights should be divisible by 4
img_width = 4000
img_height = 3000
channels = 3
# this is here to show that you probably should set the framerate of the camera and the framerate
# of the cv2 window the same.  I had problems here and this appeared to resolve them
target_framerate = 30
framerate_cv2_window = int(1000/target_framerate)
camera = camsApi.Camera(debug=True)
# TODO: Once you create your camera instance as above, then you can set your resolution as per below
#  if img_channels is not included, it will automatically be 3
#  if centre_resolution is not included, it will automatically be set to true (I'd normally have resolution centred)
camera.set_camera_resolution(img_width, img_height, img_channels=3, centre_resolution=False)
# TODO: Additionally, you can also set properties as per below
print("setting some properties")
camera.property("AcquisitionFrameRate", target_framerate)
camera.property("DeviceTemperatureSelector", "Sensor")
# TODO: the following have been left here as an example - they are not deprecated - more superseded by the new high
#  level function set_camera_resolution
# camera.property("OffsetX", offset_x)
# camera.property("OffsetY", offset_y)
# camera.property("Width", img_width)
# camera.property("Height", img_height
camera.property("TriggerSource", "Software")
camera.property("TriggerSelector", "FrameStart")
camera.property("AcquisitionMode", "Continuous")
# activates the camera - light should start flashing on the back
camera.property("TriggerMode", "On")
camera.activate()
camera.property("ExposureAuto", "off")
camera.property("ExposureTime", 1300)  #65360
camera.property("Brightness", 50)
camera.property("Gamma", 0.34)
print("done!")
brand_name = camera.property("DeviceVendorName")
model_name = camera.property("DeviceModelName")
temp = camera.property("DeviceTemperature")
color = list(np.random.random(size=3) * 256)
camera_name = camera.property("DeviceUserID")
counter = 0
print('Get sensor width, height')
# TODO: where do I get this info from??
#  Check in iCentral under "Features" - don't forget to select Guru
sensor_width = camera.property("SensorWidth")
sensor_height = camera.property("SensorHeight")

# FPS calculation variables
fps_counter = 0
fps_start_time = time.time()
current_fps = 0.0
fps_update_interval = 30  # Update FPS display every 30 frames

# Alternative: Frame time based FPS calculation
frame_times = []
max_frame_history = 10  # Keep last 10 frame times for smoother FPS calculation

while True:
    frame_start_time = time.time()
    
    if counter > target_framerate * 5:
        temp = camera.property("DeviceTemperature")  # dont grab temp every frame
        color = list(np.random.random(size=3) * 256)
        counter = 0
    
    image = camera.grab_image()
    
    # FPS Calculation Method 1: Based on frame count over time interval
    fps_counter += 1
    if fps_counter >= fps_update_interval:
        current_time = time.time()
        elapsed_time = current_time - fps_start_time
        current_fps = fps_counter / elapsed_time
        fps_counter = 0
        fps_start_time = current_time
    
    # FPS Calculation Method 2: Based on individual frame times (more responsive)
    frame_end_time = time.time()
    frame_time = frame_end_time - frame_start_time
    frame_times.append(frame_time)
    
    # Keep only the last few frame times
    if len(frame_times) > max_frame_history:
        frame_times.pop(0)
    
    # Calculate average FPS from recent frame times
    if len(frame_times) > 1:
        avg_frame_time = sum(frame_times) / len(frame_times)
        instantaneous_fps = 1.0 / avg_frame_time if avg_frame_time > 0 else 0
    else:
        instantaneous_fps = 0
    
    # Display both target and actual FPS
    cv2.putText(image, f'Target: {target_framerate}fps', (img_width - 200, 30), cv2.FONT_HERSHEY_DUPLEX, 0.7, color)
    cv2.putText(image, f'Actual: {current_fps:.1f}fps', (img_width - 200, 60), cv2.FONT_HERSHEY_DUPLEX, 0.7, color)
    cv2.putText(image, f'Instant: {instantaneous_fps:.1f}fps', (img_width - 200, 90), cv2.FONT_HERSHEY_DUPLEX, 0.7, color)
    cv2.putText(image, f'Temp {temp}c', (30, 30), cv2.FONT_HERSHEY_DUPLEX, 1, color)
    
    cv2.imshow(f'{brand_name} {model_name} USB3 Vision Camera => {camera_name}', image)
    k = cv2.waitKey(framerate_cv2_window)
    counter += 1
    if k == 27:  # Esc key to stop
        break

camera.deactivate()