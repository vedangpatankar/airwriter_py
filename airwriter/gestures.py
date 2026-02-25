"""
Gesture recognition logic.
Determines the user's intent based on hand landmarks.
"""

import math
from enum import Enum, auto
from airwriter import config

class Gesture(Enum):
    IDLE = auto()
    WRITE = auto()
    ERASE = auto()
    CHANGE_COLOR = auto()
    PAN = auto()

class GestureRecognizer:
    def determine_gesture(self, landmarks):
        """
        Analyze landmarks to determine the current gesture.
        
        Args:
            landmarks: MediaPipe normalized landmark list
            
        Returns:
            Gesture: Enum representing the detected gesture
        """
        # Get Y-coordinates (Y increases downwards)
        index_tip_y = landmarks.landmark[config.INDEX_TIP].y
        index_mcp_y = landmarks.landmark[config.INDEX_MCP].y
        middle_tip_y = landmarks.landmark[config.MIDDLE_TIP].y
        middle_mcp_y = landmarks.landmark[config.MIDDLE_MCP].y
        ring_tip_y = landmarks.landmark[config.RING_TIP].y
        ring_mcp_y = landmarks.landmark[14].y # Ring MCP/PIP
        pinky_tip_y = landmarks.landmark[config.PINKY_TIP].y
        
        # Check fingers up (Tip higher than MCP/PIP)
        index_up = index_tip_y < index_mcp_y
        middle_up = middle_tip_y < middle_mcp_y
        ring_up = ring_tip_y < ring_mcp_y
        
        # Calculate pinch distance (Thumb Tip to Index Tip) - used for OK sign
        thumb_tip = landmarks.landmark[config.THUMB_TIP]
        index_tip = landmarks.landmark[config.INDEX_TIP]
        pinch_dist = math.hypot(thumb_tip.x - index_tip.x, thumb_tip.y - index_tip.y)
        is_ok_sign = pinch_dist < 0.05

        # Check other fingers for Open Palm (Eraser) logic
        # We check PIP vs Tip
        ring_pip_y = landmarks.landmark[14].y
        pinky_pip_y = landmarks.landmark[18].y
        ring_up = ring_tip_y < ring_pip_y
        pinky_up = pinky_tip_y < pinky_pip_y

        # Gesture Logic:
        
        # 1. ERASER: 3 Fingers UP (Index, Middle, Ring UP, Pinky DOWN)
        if index_up and middle_up and ring_up and not pinky_up:
            return Gesture.ERASE

        # 2. PAN / GRAB: Fist (All 4 fingers DOWN)
        if not index_up and not middle_up and not ring_up and not pinky_up:
            return Gesture.PAN

        # 3. MOVE / HOVER: Index + Middle UP (Peace Sign)
        if index_up and middle_up and not ring_up:
            return Gesture.IDLE  # User requested "move around", which is IDLE/Hover mode

        # 4. WRITE: Index UP only (Pointing)
        if index_up and not middle_up:
            return Gesture.WRITE
            
        # Default
        return Gesture.IDLE
