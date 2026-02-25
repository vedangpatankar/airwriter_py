"""
Shared state between the GUI thread and the Camera processing thread.
"""
from airwriter import config

class SharedState:
    def __init__(self):
        self.current_color_index = 0
        self.brush_size = config.BRUSH_THICKNESS
        self.show_skeleton = True
        self.clear_requested = False
        self.running = True
        self.drawing_enabled = False  # Disabled by default
        self.two_hand_drawing = False # Disabled by default
        
        # New features
        self.auto_shape_mode = False
        self.screen_capture_mode = False
        self.reset_view_requested = False
        
        self.save_project_path = None
        self.load_project_path = None
