"""
Camera handling module.
Responsible for interacting with the webcam hardware.
"""

import cv2
import threading
import time
import numpy as np
from airwriter import config

class Camera:
    def __init__(self):
        """Initialize the camera with config settings."""
        self.cap = cv2.VideoCapture(config.CAMERA_ID)
        
        # Request native resolution to prevent stretching
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
        if not self.cap.isOpened():
            raise RuntimeError(f"Could not open camera with ID {config.CAMERA_ID}")
            
        self.frame = None
        self.success = False
        self.stopped = False
        
        # Read the first frame to ensure it's working
        self.success, frame = self.cap.read()
        if self.success:
            self.frame = np.zeros((config.FRAME_HEIGHT, config.FRAME_WIDTH, 3), dtype=np.uint8)

        # Start the thread to read frames
        self.thread = threading.Thread(target=self.update, args=(), daemon=True)
        self.thread.start()

    def update(self):
        # Keep looping infinitely until the thread is stopped
        while not self.stopped:
            # If the camera is opened, read a frame
            success, frame = self.cap.read()
            if success:
                frame = cv2.flip(frame, 1)
                
                # Prevent "stretched" or "zoomed" feeling by using letterbox padding
                h, w = frame.shape[:2]
                if h != config.FRAME_HEIGHT or w != config.FRAME_WIDTH:
                    # Calculate scale to fit within target frame exactly
                    scale = min(config.FRAME_WIDTH / w, config.FRAME_HEIGHT / h)
                    nw = int(w * scale)
                    nh = int(h * scale)
                    
                    # Resize keeping aspect ratio
                    resized = cv2.resize(frame, (nw, nh), interpolation=cv2.INTER_LINEAR)
                    
                    # Create black letterbox background
                    boxed_frame = np.zeros((config.FRAME_HEIGHT, config.FRAME_WIDTH, 3), dtype=np.uint8)
                    
                    # Center the video on the canvas
                    sx = (config.FRAME_WIDTH - nw) // 2
                    sy = (config.FRAME_HEIGHT - nh) // 2
                    boxed_frame[sy:sy+nh, sx:sx+nw] = resized
                    frame = boxed_frame

                self.success = True
                self.frame = frame
            else:
                self.success = False
            # Small sleep to prevent maxing out CPU
            time.sleep(0.005)

    def read(self):
        """
        Return the most recently read frame.
        
        Returns:
            frame: The current video frame (BGR)
            success: Boolean indicating if read was successful
        """
        # Return the latest frame
        return self.frame, self.success

    def release(self):
        """Release the camera resource."""
        self.stopped = True
        self.thread.join()
        if self.cap.isOpened():
            self.cap.release()
