"""
Hand tracking module using modern MediaPipe Tasks API.
Robust implementation that doesn't rely on deprecated mp.solutions.
"""

import os
import cv2
import time
import mediapipe as mp
import urllib.request
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from airwriter import config

class HandTracker:
    def __init__(self):
        """Initialize MediaPipe Hands using Tasks API."""
        self._ensure_model_exists()
        
        # Create Hand Landmarker options
        base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=config.MAX_HANDS,
            min_hand_detection_confidence=config.DETECTION_CONFIDENCE,
            min_hand_presence_confidence=config.TRACKING_CONFIDENCE,
            min_tracking_confidence=config.TRACKING_CONFIDENCE,
            running_mode=vision.RunningMode.VIDEO
        )
        
        # Create the landmarker
        self.landmarker = vision.HandLandmarker.create_from_options(options)
        self.start_time = time.time()
        
        # Define connections manually since mp.solutions might be missing
        self.HAND_CONNECTIONS = [
            (0, 1), (1, 2), (2, 3), (3, 4),
            (0, 5), (5, 6), (6, 7), (7, 8),
            (0, 9), (9, 10), (10, 11), (11, 12),
            (0, 13), (13, 14), (14, 15), (15, 16),
            (0, 17), (17, 18), (18, 19), (19, 20),
            (5, 9), (9, 13), (13, 17), (0, 17)
        ]

    def _ensure_model_exists(self):
        """Download the model file if it doesn't exist."""
        if not os.path.exists('hand_landmarker.task'):
            print("Downloading MediaPipe model...")
            url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            urllib.request.urlretrieve(url, 'hand_landmarker.task')

    def find_hands(self, frame, draw=True):
        """
        Detect hands in the frame using Tasks API.
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        timestamp_ms = int((time.time() - self.start_time) * 1000)
        detection_result = self.landmarker.detect_for_video(mp_image, timestamp_ms)
        
        # Wrap result to look like the old 'results' object for compatibility
        # structure: results.multi_hand_landmarks = [landmark_list]
        # where landmark_list has .landmark = [l0, l1...]
        class ResultsWrapper:
            def __init__(self):
                self.multi_hand_landmarks = []
        
        results = ResultsWrapper()
        
        if detection_result.hand_landmarks:
            for hand_landmarks_list in detection_result.hand_landmarks:
                # Convert to object with .landmark attribute
                class LandmarkListWrapper:
                    def __init__(self, landmarks):
                        self.landmark = landmarks
                
                # Convert landmarks to objects with x,y,z
                converted_landmarks = []
                for lm in hand_landmarks_list:
                    converted_landmarks.append(lm) # objects already have x,y,z
                
                results.multi_hand_landmarks.append(LandmarkListWrapper(converted_landmarks))
                
                if draw:
                    self._draw_landmarks(frame, converted_landmarks)
                    
        return frame, results

    def _draw_landmarks(self, image, landmarks):
        """Draw skeleton manually."""
        h, w, c = image.shape
        coords = []
        
        # Draw points
        for lm in landmarks:
            cx, cy = int(lm.x * w), int(lm.y * h)
            coords.append((cx, cy))
            cv2.circle(image, (cx, cy), 5, (255, 0, 255), cv2.FILLED)
            
        # Draw connections
        for p1, p2 in self.HAND_CONNECTIONS:
            if p1 < len(coords) and p2 < len(coords):
                cv2.line(image, coords[p1], coords[p2], (0, 255, 0), 2)

    def get_landmark_pos(self, hand_landmarks, width, height, landmark_id):
        """Get pixel coordinates."""
        lm = hand_landmarks.landmark[landmark_id]
        cx, cy = int(lm.x * width), int(lm.y * height)
        return cx, cy
