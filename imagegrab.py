import cv2
import camsApi
import sys
import time

def test_camera_connection():
    """
    Test different ways to connect to the ContrasTech Mars4096S camera
    """
    print("CAMERA CONNECTION DIAGNOSTIC TOOL")
    print("="*50)
    print("Testing multiple ways to connect to the ContrasTech Mars4096S camera...")
    print("="*50)
    
    # List of different parameter combinations to try
    connection_methods = [
        {"method": "Default (no parameters)", "params": {"debug": True}},
        {"method": "Index 0", "params": {"index": 0, "debug": True}},
        {"method": "Index 1", "params": {"index": 1, "debug": True}},
        {"method": "Device ID", "params": {"device_id": "2e03:0001", "debug": True}},
        {"method": "Camera ID", "params": {"camera_id": "2e03:0001", "debug": True}},
        {"method": "Serial", "params": {"serial": "2e03:0001", "debug": True}},
        {"method": "Model", "params": {"model": "Mars4096S-32uc", "debug": True}},
        # More combinations can be added as needed
    ]
    
    for method in connection_methods:
        print(f"\nTrying: {method['method']}")
        print(f"Parameters: {method['params']}")
        
        try:
            # Create a camera instance with the current parameters
            start_time = time.time()
            camera = camsApi.Camera(**method['params'])
            
            # If we get here, connection was successful
            print(f"✅ SUCCESS: Connected in {time.time() - start_time:.2f} seconds")
            
            # Try to get some basic info
            try:
                vendor = camera.property("DeviceVendorName")
                model = camera.property("DeviceModelName")
                print(f"   Camera info: {vendor} {model}")
                
                # Success! We can now deactivate this camera and continue testing
                try:
                    camera.deactivate()
                    print("   Camera deactivated successfully")
                except Exception as e:
                    print(f"   Warning: Could not deactivate camera properly: {e}")
                    
            except Exception as e:
                print(f"   Connected but couldn't get camera info: {e}")
                
        except Exception as e:
            print(f"❌ FAILED: {e}")
    
    print("\n"+"="*50)
    print("Diagnostic complete")
    print("="*50)

if __name__ == "__main__":
    test_camera_connection()