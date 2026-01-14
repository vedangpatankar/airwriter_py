"""
Camera handling module.
Responsible for interacting with the webcam hardware.
"""

import cv2
from airwriter import config

class Camera:
    def __init__(self):
        """Initialize the camera with config settings."""
        self.cap = cv2.VideoCapture(config.CAMERA_ID)
        
        # Set resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
        
        if not self.cap.isOpened():
            raise RuntimeError(f"Could not open camera with ID {config.CAMERA_ID}")

    def read(self):
        """
        Read a frame from the camera.
        
        Returns:
            frame: The current video frame (BGR)
            success: Boolean indicating if read was successful
        """
        success, frame = self.cap.read()
        if success:
            # Flip horizontally for natural interaction (mirror effect)
            frame = cv2.flip(frame, 1)
        return frame, success

    def release(self):
        """Release the camera resource."""
        if self.cap.isOpened():
            self.cap.release()
