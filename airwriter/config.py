"""
Configuration settings for the Air Writing Board.
This file contains all constants and adjustable parameters.
"""

# Camera Settings
CAMERA_ID = 0
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
FPS = 30
USE_VIRTUAL_CAM = True # Enable/Disable Virtual Camera Integration
SHOW_LOCAL_WINDOW = False # Show the old OpenCV window (set to False for purely background operation)
FLIP_VIRTUAL_CAM = True # Flips output for virtual cam to fix Google Meet's local mirror effect

# Colors (BGR Format for OpenCV)
COLOR_WHITE = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)
COLOR_RED = (0, 0, 255)
COLOR_GREEN = (0, 255, 0)
COLOR_BLUE = (255, 0, 0)
COLOR_YELLOW = (0, 255, 255)
COLOR_MAGENTA = (255, 0, 255)
COLOR_CYAN = (255, 255, 0)

# Color Palette for Selection
COLORS = [COLOR_WHITE, COLOR_RED, COLOR_GREEN, COLOR_BLUE, COLOR_YELLOW, COLOR_MAGENTA, COLOR_CYAN]

# Drawing Settings
DRAWING_COLOR = COLOR_WHITE  # Default color
BRUSH_THICKNESS = 10
MIN_BRUSH_THICKNESS = 3
MAX_BRUSH_THICKNESS = 30
ERASER_THICKNESS = 40  # Medial size for eraser
SMOOTHING_FACTOR = 5  # Number of points to smooth over (deque size)

# Hand Tracking Settings
MAX_HANDS = 2
DETECTION_CONFIDENCE = 0.7
TRACKING_CONFIDENCE = 0.7

# Landmark Indices (MediaPipe Hands)
THUMB_TIP = 4
INDEX_MCP = 5
INDEX_TIP = 8
MIDDLE_MCP = 9
MIDDLE_TIP = 12
RING_TIP = 16
PINKY_TIP = 20

# UI Settings
WINDOW_NAME = "Air Writing Virtual Whiteboard"
GUIDELINES = [
    "Index UP: Write",
    "Index + Middle UP: Move",
    "Open Palm: Eraser",
    "OK Sign (Pinch): Change Color",
    "Keys: S=Save, +/-=Brush, H=Hide Hand"
]
