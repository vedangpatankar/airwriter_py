"""
Canvas handling module.
Manages the virtual whiteboard drawing surface, including infinite canvas (pan/zoom), shape recognition, and multi-hand processing.
"""

import numpy as np
import cv2
from collections import deque
from airwriter import config
from datetime import datetime
import math

class Canvas:
    def __init__(self, frame_width, frame_height):
        # We create a large internal buffer (4000x3000) for panning and zooming.
        self.internal_width = 4000
        self.internal_height = 3000
        self.image = np.zeros((self.internal_height, self.internal_width, 3), np.uint8)
        self.temp_image = np.zeros((self.internal_height, self.internal_width, 3), np.uint8)
        
        # Viewport params 
        # offset represents the top-left corner of the viewing window within the internal canvas
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.offset_x = (self.internal_width - frame_width) / 2.0
        self.offset_y = (self.internal_height - frame_height) / 2.0
        self.scale = 1.0
        
        # Multi-hand tracking state (dicts keyed by hand_id)
        self.points = {}
        self.prev_point = {}
        self.current_stroke = {}
        self.stroke_color = {}
        self.stroke_thickness = {}

    def _screen_to_canvas(self, x, y):
        # Applies inverse transform from screen to unscaled internal canvas coordinates
        cx = int((x / self.scale) + self.offset_x)
        cy = int((y / self.scale) + self.offset_y)
        return cx, cy
        
    def init_hand(self, hand_id):
        if hand_id not in self.points:
            self.points[hand_id] = deque(maxlen=config.SMOOTHING_FACTOR)
            self.prev_point[hand_id] = None
            self.current_stroke[hand_id] = []

    def clear(self):
        """Clear the entire canvas."""
        self.image[:] = 0
        self.temp_image[:] = 0
        self.points.clear()
        self.prev_point.clear()
        self.current_stroke.clear()
        
    def draw_point(self, x, y, color, thickness, hand_id=0, auto_shape_mode=False):
        self.init_hand(hand_id)
        
        # Transform coordinates
        cx, cy = self._screen_to_canvas(x, y)
        thick = max(1, int(thickness / self.scale))
        
        self.current_stroke[hand_id].append((cx, cy))
        self.stroke_color[hand_id] = color
        self.stroke_thickness[hand_id] = thick
        
        if self.prev_point.get(hand_id) is None:
            self.prev_point[hand_id] = (cx, cy)
            return
            
        target_canvas = self.temp_image if auto_shape_mode else self.image
        
        # Draw a perfectly continuous anti-aliased line from the last frame's point to this frame's point
        # This completely solves the "fast drawing" disconnects and lag
        cv2.line(target_canvas, self.prev_point[hand_id], (cx, cy), color, thick, cv2.LINE_AA)
            
        self.prev_point[hand_id] = (cx, cy)

    def erase_point(self, x, y, thickness, hand_id=0):
        self.init_hand(hand_id)
        cx, cy = self._screen_to_canvas(x, y)
        thick = max(1, int(thickness / self.scale))
        
        # Erasing acts on both the main image and temp image
        cv2.circle(self.image, (cx, cy), thick, config.COLOR_BLACK, cv2.FILLED)
        cv2.circle(self.temp_image, (cx, cy), thick, config.COLOR_BLACK, cv2.FILLED)
        
        self.prev_point[hand_id] = None
        self.points[hand_id].clear()
        self.current_stroke[hand_id].clear()

    def pan(self, dx, dy):
        """Pan the canvas. dx and dy are in screen coordinates."""
        self.offset_x -= dx / self.scale
        self.offset_y -= dy / self.scale
        # Optional: clamp to internal buffer bounds, but we can let them pan a bit offscreen
        self.offset_x = max(0, min(self.internal_width - self.frame_width / self.scale, self.offset_x))
        self.offset_y = max(0, min(self.internal_height - self.frame_height / self.scale, self.offset_y))

    def zoom(self, scale_change, center_x, center_y):
        """Zoom the canvas centering around the given point."""
        old_scale = self.scale
        new_scale = max(0.2, min(5.0, self.scale * scale_change))
        
        if old_scale == new_scale:
            return
            
        cx = (center_x / old_scale) + self.offset_x
        cy = (center_y / old_scale) + self.offset_y
        
        self.scale = new_scale
        
        self.offset_x = cx - (center_x / self.scale)
        self.offset_y = cy - (center_y / self.scale)
        
        self.offset_x = max(0, min(self.internal_width - self.frame_width / self.scale, self.offset_x))
        self.offset_y = max(0, min(self.internal_height - self.frame_height / self.scale, self.offset_y))


    def stop_stroke(self, hand_id=0, auto_shape_mode=False):
        if hand_id not in self.current_stroke or not self.current_stroke[hand_id]:
            return
            
        if auto_shape_mode:
            pts = np.array(self.current_stroke[hand_id])
            shape_drawn = False
            
            if len(pts) > 10:
                color = self.stroke_color.get(hand_id, config.COLOR_WHITE)
                thickness = self.stroke_thickness.get(hand_id, 3)
                
                peri = cv2.arcLength(pts, True)
                approx = cv2.approxPolyDP(pts, 0.04 * peri, True)
                
                if len(approx) == 3:
                    cv2.drawContours(self.image, [approx], 0, color, thickness, cv2.LINE_AA)
                    shape_drawn = True
                elif len(approx) == 4:
                    x, y, w, h = cv2.boundingRect(approx)
                    cv2.rectangle(self.image, (x, y), (x+w, y+h), color, thickness, cv2.LINE_AA)
                    shape_drawn = True
                else:
                    (x,y), radius = cv2.minEnclosingCircle(pts)
                    center = (int(x), int(y))
                    radius = int(radius)
                    area = cv2.contourArea(pts)
                    circle_area = math.pi * (radius ** 2)
                    if circle_area > 0 and (area / circle_area) > 0.6:
                        cv2.circle(self.image, center, radius, color, thickness, cv2.LINE_AA)
                        shape_drawn = True
            
            if not shape_drawn:
                # Fallback: copy the raw points into the main image
                color = self.stroke_color.get(hand_id, config.COLOR_WHITE)
                thickness = self.stroke_thickness.get(hand_id, 3)
                for i in range(1, len(pts)):
                    cv2.line(self.image, tuple(pts[i-1]), tuple(pts[i]), color, thickness, cv2.LINE_AA)
                    
            self.temp_image[:] = 0

        self.prev_point[hand_id] = None
        self.points[hand_id].clear()
        self.current_stroke[hand_id].clear()

    def merge_with_frame(self, frame):
        # 1. Combine self.image and self.temp_image (for raw strokes actively being drawn in auto-shape mode)
        composite_canvas = cv2.bitwise_or(self.image, self.temp_image)
        
        # 2. Extract viewport
        scale_w = int(self.frame_width / self.scale)
        scale_h = int(self.frame_height / self.scale)
        
        x1 = max(0, int(self.offset_x))
        y1 = max(0, int(self.offset_y))
        x2 = min(self.internal_width, x1 + scale_w)
        y2 = min(self.internal_height, y1 + scale_h)
        
        view = composite_canvas[y1:y2, x1:x2]
        
        # Resize to actual screen frame
        if view.shape[0] > 0 and view.shape[1] > 0:
            view = cv2.resize(view, (self.frame_width, self.frame_height), interpolation=cv2.INTER_LINEAR)
        else:
            view = np.zeros((self.frame_height, self.frame_width, 3), np.uint8)
            
        # Merge View onto frame
        img_gray = cv2.cvtColor(view, cv2.COLOR_BGR2GRAY)
        _, img_inv = cv2.threshold(img_gray, 10, 255, cv2.THRESH_BINARY_INV)
        img_inv = cv2.cvtColor(img_inv, cv2.COLOR_GRAY2BGR)
        
        # Guarantee frame dimensions perfectly match the internal canvas viewport to prevent bitwise crash
        if frame.shape[:2] != (self.frame_height, self.frame_width):
            frame = cv2.resize(frame, (self.frame_width, self.frame_height))
            
        frame = cv2.bitwise_and(frame, img_inv)
        frame = cv2.bitwise_or(frame, view)
        
        return frame
        
    def save_project(self, filename):
        cv2.imwrite(filename, self.image)
        return filename
        
    def load_project(self, filename):
        loaded = cv2.imread(filename)
        if loaded is not None:
             h, w, _ = loaded.shape
             # Place the loaded image in the center or top left
             self.image[:] = 0
             self.temp_image[:] = 0
             mh = min(h, self.internal_height)
             mw = min(w, self.internal_width)
             self.image[0:mh, 0:mw] = loaded[0:mh, 0:mw]
             return True
        return False
