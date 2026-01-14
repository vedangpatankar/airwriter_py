"""
Canvas handling module.
Manages the virtual whiteboard drawing surface.
"""

import numpy as np
import cv2
from collections import deque
from airwriter import config

class Canvas:
    def __init__(self, width, height):
        """
        Initialize the drawing canvas.
        
        Args:
            width: Canvas width
            height: Canvas height
        """
        # Create a black blank image (all zeros)
        self.image = np.zeros((height, width, 3), np.uint8)
        self.width = width
        self.height = height
        
        # Define deque for smooth drawing (stores (x, y) points)
        self.points = deque(maxlen=config.SMOOTHING_FACTOR)
        
        # State
        self.prev_point = None

    def clear(self):
        """Clear the entire canvas."""
        self.image[:] = 0
        self.points.clear()
        self.prev_point = None

    def draw_point(self, x, y, color, thickness):
        """
        Draw a smoothed line from previous point to current point (x, y).
        Uses Bezier curve interpolation for smoother strokes.
        
        Args:
            x: Current X coordinate
            y: Current Y coordinate
            color: Color tuple (B, G, R)
            thickness: Line thickness
        """
        self.points.appendleft((x, y))
        
        if self.prev_point is None:
            self.prev_point = (x, y)
            return
        
        # Use Bezier curve smoothing if we have enough points
        if len(self.points) >= 3:
            # Get last 3 points for quadratic Bezier
            pts = list(self.points)[:3]
            
            # Generate smooth curve points
            smooth_pts = []
            for t in np.linspace(0, 1, 10):
                # Quadratic Bezier formula: B(t) = (1-t)²P0 + 2(1-t)tP1 + t²P2
                bx = int((1-t)**2 * pts[2][0] + 2*(1-t)*t * pts[1][0] + t**2 * pts[0][0])
                by = int((1-t)**2 * pts[2][1] + 2*(1-t)*t * pts[1][1] + t**2 * pts[0][1])
                smooth_pts.append((bx, by))
            
            # Draw smoothed polyline
            if len(smooth_pts) > 1:
                cv2.polylines(self.image, [np.array(smooth_pts)], False, color, thickness, cv2.LINE_AA)
        else:
            # Not enough points yet, draw simple line
            cv2.line(self.image, self.prev_point, (x, y), color, thickness)
        
        self.prev_point = (x, y)

    def save_to_file(self, filename=None):
        """
        Save the current canvas to a PNG file.
        
        Args:
            filename: Optional filename. If None, generates timestamp-based name.
            
        Returns:
            str: The filename that was saved
        """
        if filename is None:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"airwriting_{timestamp}.png"
        
        cv2.imwrite(filename, self.image)
        return filename

    def erase_point(self, x, y, thickness):
        """
        Erase content at the given point (set to black/transparent).
        
        Args:
            x: X coordinate
            y: Y coordinate
            thickness: Radius of eraser
        """
        # Draw a black filled circle to 'erase' the white/colored ink
        # In our merge logic, black (0,0,0) allows the background to show through.
        cv2.circle(self.image, (x, y), thickness, config.COLOR_BLACK, cv2.FILLED)
        # Reset stroke continuity when erasing
        self.prev_point = None
        self.points.clear()

    def stop_stroke(self):
        """Reset the stroke state (lift pen)."""
        self.prev_point = None
        self.points.clear()

    def merge_with_frame(self, frame):
        """
        Overlay the canvas drawing onto the camera frame.
        
        Args:
            frame: The camera video frame
            
        Returns:
            merged: The combined image
        """
        # Create a mask of the drawing
        img_gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        _, img_inv = cv2.threshold(img_gray, 50, 255, cv2.THRESH_BINARY_INV)
        
        # Convert to BGR so it matches frame dimensions
        img_inv = cv2.cvtColor(img_inv, cv2.COLOR_GRAY2BGR)
        
        # Black-out the area of the drawing in the frame
        frame = cv2.bitwise_and(frame, img_inv)
        
        # Add the drawing to the frame
        frame = cv2.bitwise_or(frame, self.image)
        
        return frame
