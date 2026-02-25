"""
Main Application Entry Point.
Initializes modules, GUI, and runs the background processing loop.
"""

import cv2
import sys
import threading
import math
import time

from airwriter import config
from airwriter.camera import Camera
from airwriter.hand_tracker import HandTracker
from airwriter.gestures import GestureRecognizer, Gesture
from airwriter.canvas import Canvas

from airwriter.shared_state import SharedState
from airwriter.gui import ControlPanel

try:
    import pyvirtualcam
except ImportError:
    pyvirtualcam = None

try:
    import mss
    import numpy as np
except ImportError:
    mss = None

def run_camera_loop(state):
    print("Initializing Camera & Tracking Engine...")
    
    # Initialize implementation modules
    try:
        cam = Camera()
        tracker = HandTracker()
        recognizer = GestureRecognizer()
        canvas = Canvas(config.FRAME_WIDTH, config.FRAME_HEIGHT)
    except Exception as e:
        print(f"Error initializing modules: {e}")
        state.running = False
        return
        
    sct = mss.mss() if mss is not None else None
    
    vcam = None
    if getattr(config, 'USE_VIRTUAL_CAM', True) and pyvirtualcam is not None:
        try:
            vcam = pyvirtualcam.Camera(width=config.FRAME_WIDTH, height=config.FRAME_HEIGHT, fps=config.FPS)
            print(f"Virtual camera started: {vcam.device} ({vcam.width}x{vcam.height} @ {vcam.fps}fps)")
        except Exception as e:
            print(f"Warning: Failed to start virtual camera (is OBS installed?). {e}")
            vcam = None

    print("Background engine running...")

    prev_pan_pos = {}
    prev_frame_id = None
    
    while state.running:
        # Check GUI states
        if state.clear_requested:
            canvas.clear()
            state.clear_requested = False
            
        if state.reset_view_requested:
            canvas.scale = 1.0
            canvas.offset_x = (canvas.internal_width - canvas.frame_width) / 2.0
            canvas.offset_y = (canvas.internal_height - canvas.frame_height) / 2.0
            state.reset_view_requested = False
            
        if state.save_project_path:
            canvas.save_project(state.save_project_path)
            print(f"Project saved to {state.save_project_path}")
            state.save_project_path = None
            
        if state.load_project_path:
            canvas.load_project(state.load_project_path)
            print(f"Project loaded from {state.load_project_path}")
            state.load_project_path = None

        # 1. Read Camera
        frame, success = cam.read()
        if not success or frame is None:
            time.sleep(0.005)
            continue
            
        # Optimization: Don't process the exact same frame from the webcam repeatedly
        if id(frame) == prev_frame_id:
            time.sleep(0.005)
            continue
            
        prev_frame_id = id(frame)
            
        # Get background (either screen capture or camera frame)
        if state.screen_capture_mode and sct is not None:
            try:
                # Grab primary monitor (index 1 is usually the main monitor)
                monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
                sct_img = sct.grab(monitor)
                bg_frame = np.array(sct_img)
                bg_frame = cv2.cvtColor(bg_frame, cv2.COLOR_BGRA2BGR)
                # Use INTER_NEAREST or INTER_LINEAR for fastest downscaling
                bg_frame = cv2.resize(bg_frame, (config.FRAME_WIDTH, config.FRAME_HEIGHT), interpolation=cv2.INTER_NEAREST)
            except Exception as e:
                print(f"Screen capture failed: {e}")
                bg_frame = frame.copy()
        else:
            bg_frame = frame.copy()

        # 2. Detect Hands on the raw camera frame
        _, results = tracker.find_hands(frame, draw=False)  # We draw skeleton manually later

        if results.multi_hand_landmarks:
            active_hands = []
            
            # Logic: Slice the results if User disabled Two-Hand Drawing
            hands_to_process = results.multi_hand_landmarks
            if not getattr(state, 'two_hand_drawing', False):
                hands_to_process = hands_to_process[:1] # Only keep the very first detected hand
            
            # First pass: collect hand gestures and positions
            for i, hand_lms in enumerate(hands_to_process):
                # Draw skeleton if requested
                if state.show_skeleton:
                    tracker._draw_landmarks(bg_frame, hand_lms.landmark)
                    
                gesture = recognizer.determine_gesture(hand_lms)
                cx, cy = tracker.get_landmark_pos(hand_lms, config.FRAME_WIDTH, config.FRAME_HEIGHT, config.INDEX_TIP)
                palm_cx, palm_cy = tracker.get_landmark_pos(hand_lms, config.FRAME_WIDTH, config.FRAME_HEIGHT, config.MIDDLE_MCP)
                
                active_hands.append({
                    'id': i,
                    'gesture': gesture,
                    'pos': (cx, cy),
                    'palm': (palm_cx, palm_cy)
                })
                
            # Check for zoom (two hands panning/fisting apart)
            zooming = False
            if len(active_hands) >= 2:
                h1, h2 = active_hands[0], active_hands[1]
                # Pinch Zoom Logic: Distance between two index fingers
                # We can trigger it if BOTH hands are in "PAN" mode and drawing is enabled
                if h1['gesture'] == Gesture.PAN and h2['gesture'] == Gesture.PAN and state.drawing_enabled:
                    zooming = True
                    dist = math.hypot(h1['pos'][0] - h2['pos'][0], h1['pos'][1] - h2['pos'][1])
                    cx_center = (h1['pos'][0] + h2['pos'][0]) / 2.0
                    cy_center = (h1['pos'][1] + h2['pos'][1]) / 2.0
                    
                    if 'zoom_dist' in prev_pan_pos:
                        scale_change = dist / max(1, prev_pan_pos['zoom_dist'])
                        canvas.zoom(scale_change, cx_center, cy_center)
                        
                    prev_pan_pos['zoom_dist'] = dist
                    
            if not zooming and 'zoom_dist' in prev_pan_pos:
                del prev_pan_pos['zoom_dist']

            # Second pass: Process individual hands
            current_hand_ids = set()
            for hand in active_hands:
                h_id = hand['id']
                gesture = hand['gesture']
                cx, cy = hand['pos']
                current_hand_ids.add(h_id)
                
                if zooming:
                    # Ignore other gestures if we are currently zooming with two hands
                    canvas.stop_stroke(hand_id=h_id, auto_shape_mode=state.auto_shape_mode)
                    continue

                if not state.drawing_enabled:
                    # Ignore drawing/erasing/panning if disabled
                    canvas.stop_stroke(hand_id=h_id, auto_shape_mode=state.auto_shape_mode)
                    if h_id in prev_pan_pos: del prev_pan_pos[h_id]
                    # We can still show the tracker/cursor 
                    cv2.circle(bg_frame, (cx, cy), 5, (200, 200, 200), cv2.FILLED)
                    continue

                if gesture == Gesture.WRITE:
                    canvas.draw_point(cx, cy, config.COLORS[state.current_color_index], state.brush_size, hand_id=h_id, auto_shape_mode=state.auto_shape_mode)
                    cv2.circle(bg_frame, (cx, cy), state.brush_size, config.COLORS[state.current_color_index], cv2.FILLED)
                    if h_id in prev_pan_pos: del prev_pan_pos[h_id]
                    
                elif gesture == Gesture.ERASE:
                    canvas.stop_stroke(hand_id=h_id, auto_shape_mode=state.auto_shape_mode)
                    erase_x, erase_y = hand['palm']
                    canvas.erase_point(erase_x, erase_y, config.ERASER_THICKNESS, hand_id=h_id)
                    cv2.circle(bg_frame, (erase_x, erase_y), config.ERASER_THICKNESS, config.COLOR_WHITE, 2)
                    if h_id in prev_pan_pos: del prev_pan_pos[h_id]
                    
                elif gesture == Gesture.PAN:
                    canvas.stop_stroke(hand_id=h_id, auto_shape_mode=state.auto_shape_mode)
                    cv2.circle(bg_frame, (cx, cy), 10, (100, 255, 100), cv2.FILLED)
                    if h_id in prev_pan_pos:
                        dx = cx - prev_pan_pos[h_id][0]
                        dy = cy - prev_pan_pos[h_id][1]
                        canvas.pan(dx, dy)
                    prev_pan_pos[h_id] = (cx, cy)
                                               
                else: # IDLE
                    canvas.stop_stroke(hand_id=h_id, auto_shape_mode=state.auto_shape_mode)
                    cv2.circle(bg_frame, (cx, cy), 5, (200, 200, 200), cv2.FILLED)
                    if h_id in prev_pan_pos: del prev_pan_pos[h_id]
                    
            # Stop stroke for any hand that disappeared
            for old_id in list(canvas.current_stroke.keys()):
                if old_id not in current_hand_ids:
                    canvas.stop_stroke(hand_id=old_id, auto_shape_mode=state.auto_shape_mode)
                    if old_id in prev_pan_pos: del prev_pan_pos[old_id]
                
        else:
            # Stop all strokes if hands lost
            for h_id in list(canvas.current_stroke.keys()):
                canvas.stop_stroke(hand_id=h_id, auto_shape_mode=state.auto_shape_mode)
            prev_pan_pos.clear()

        # 5. Merge Canvas and Frame (bg_frame is webcam or screen capture)
        final_frame = canvas.merge_with_frame(bg_frame)

        # 6. Send directly to Virtual Camera
        if vcam is not None:
            try:
                rgb_frame = cv2.cvtColor(final_frame, cv2.COLOR_BGR2RGB)
                if getattr(config, 'FLIP_VIRTUAL_CAM', True): # Mirror compensation
                    rgb_frame = cv2.flip(rgb_frame, 1)
                
                vcam.send(rgb_frame)
            except Exception:
                pass # Ignore if frame send fails

    # Cleanup
    if vcam is not None:
        vcam.close()
    cam.release()
    print("Background engine stopped cleanly.")

def main():
    state = SharedState()
    
    bg_thread = threading.Thread(target=run_camera_loop, args=(state,), daemon=True)
    bg_thread.start()
    
    print("Launching Tkinter GPU Control Panel...")
    app = ControlPanel(state)
    app.mainloop()

if __name__ == "__main__":
    main()
