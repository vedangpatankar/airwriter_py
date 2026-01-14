"""
Main Application Entry Point.
Initializes modules and runs the main loop.
"""

import cv2
import sys
from airwriter import config
from airwriter.camera import Camera
from airwriter.hand_tracker import HandTracker
from airwriter.gestures import GestureRecognizer, Gesture
from airwriter.canvas import Canvas

import time

def main():
    print("Starting Air Writing Board...")
    
    # Initialize implementation modules
    try:
        cam = Camera()
        tracker = HandTracker()
        recognizer = GestureRecognizer()
        canvas = Canvas(config.FRAME_WIDTH, config.FRAME_HEIGHT)
    except Exception as e:
        print(f"Error initializing modules: {e}")
        sys.exit(1)
        
    # State variables
    current_color_index = 0
    last_color_switch_time = 0
    COLOR_SWITCH_DELAY = 0.5 # Seconds
    
    # Brush size control
    current_brush_size = config.BRUSH_THICKNESS
    
    # Hand skeleton visibility toggle
    show_hand_skeleton = True

    print("System ready.")

    # Initialize window to ensure getWindowProperty works
    cv2.namedWindow(config.WINDOW_NAME)

    while True:
        # Check if window was closed (X button)
        # Note: WND_PROP_VISIBLE returns >= 1 if visible. 
        # However, checking it at the start of loop is robust given namedWindow.
        try:
            if cv2.getWindowProperty(config.WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
                break
        except:
            pass

        # 1. Read Camera
        frame, success = cam.read()
        if not success:
            print("Failed to read frame.")
            break

        # 2. Detect Hands
        frame, results = tracker.find_hands(frame, draw=show_hand_skeleton)

        gesture_detected = Gesture.IDLE
        fingertip_pos = None

        # 3. Process Logic if hands found
        if results.multi_hand_landmarks:
            hand_lms = results.multi_hand_landmarks[0]
            
            # Determine Gesture
            gesture_detected = recognizer.determine_gesture(hand_lms)
            
            # Get Index Fingertip Position (Drawing/Cursor Point)
            fingertip_pos = tracker.get_landmark_pos(
                hand_lms, config.FRAME_WIDTH, config.FRAME_HEIGHT, config.INDEX_TIP
            )
            cx, cy = fingertip_pos
            
            # Get Middle Fingertip Position (For Eraser Sizing if needed, or Palm Center)
            # For Open Palm Eraser, we use the Middle Finger MCP (Index 9) as the palm center anchor
            palm_center = tracker.get_landmark_pos(
                hand_lms, config.FRAME_WIDTH, config.FRAME_HEIGHT, config.MIDDLE_MCP
            )

            # 4. Handle Gestures
            if gesture_detected == Gesture.WRITE:
                canvas.draw_point(cx, cy, config.COLORS[current_color_index], current_brush_size)
                # Visual Indicator: Color Circle at Index Tip
                cv2.circle(frame, (cx, cy), current_brush_size, config.COLORS[current_color_index], cv2.FILLED)
                
            elif gesture_detected == Gesture.ERASE:
                # Eraser Mode (Open Palm)
                erase_x, erase_y = palm_center
                
                # Use a larger eraser for palm
                canvas.erase_point(erase_x, erase_y, config.ERASER_THICKNESS)
                
                # Visual Indicator: White outlined circle at palm center
                cv2.circle(frame, (erase_x, erase_y), config.ERASER_THICKNESS, config.COLOR_WHITE, 2)
                cv2.putText(frame, "ERASING", (erase_x - 30, erase_y - 50), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, config.COLOR_WHITE, 2)
                           
            elif gesture_detected == Gesture.CHANGE_COLOR:
                # Debounce logic
                current_time = time.time()
                if current_time - last_color_switch_time > COLOR_SWITCH_DELAY:
                    current_color_index = (current_color_index + 1) % len(config.COLORS)
                    last_color_switch_time = current_time
                
                # Visual Indicator: Text near Pinch
                # We use Index Tip (cx, cy) for the indicator location
                cv2.putText(frame, "OK! COLOR CHANGE", (cx + 20, cy), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, config.COLORS[current_color_index], 2)
                
            else: # IDLE (Move Around / Hover)
                # Just show cursor so user knows where they are
                canvas.stop_stroke()
                cv2.circle(frame, (cx, cy), 5, (200, 200, 200), cv2.FILLED)  # Grey cursor
                cv2.putText(frame, "MOVE", (cx + 15, cy - 15), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
                
        else:
            canvas.stop_stroke()

        # 5. Merge Canvas and Frame
        final_frame = canvas.merge_with_frame(frame)
        
        # 6. Draw UI Layer
        
        # Draw Color Palette Header
        for i, color in enumerate(config.COLORS):
            x1 = 10 + i * 60
            y1 = 10
            x2 = x1 + 50
            y2 = 60
            
            # Highlight selected color
            thickness = -1 # Filled
            if i == current_color_index:
                cv2.rectangle(final_frame, (x1-3, y1-3), (x2+3, y2+3), config.COLOR_WHITE, 3)
                
            cv2.rectangle(final_frame, (x1, y1), (x2, y2), color, thickness)
            
        # Draw Guidelines
        y_text = 100
        for line in config.GUIDELINES:
            cv2.putText(final_frame, line, (10, y_text), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 2)
            y_text += 30

        # Status Text
        status_text = f"Mode: {gesture_detected.name}"
        cv2.putText(final_frame, status_text, (config.FRAME_WIDTH - 250, 40), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, config.COLOR_MAGENTA, 2)
        
        # Brush Size Indicator
        brush_text = f"Brush: {current_brush_size}px"
        cv2.putText(final_frame, brush_text, (config.FRAME_WIDTH - 250, 80), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)

        # 7. Show Result
        cv2.imshow(config.WINDOW_NAME, final_frame)

        # 8. Handle Keyboard Input
        key = cv2.waitKey(1)
        
        if key == 27: # ESC - Exit
            break
        elif key == ord('s') or key == ord('S'): # Save
            filename = canvas.save_to_file()
            print(f"✅ Saved drawing to: {filename}")
        elif key == ord('+') or key == ord('='): # Increase brush size
            current_brush_size = min(current_brush_size + 2, config.MAX_BRUSH_THICKNESS)
        elif key == ord('-') or key == ord('_'): # Decrease brush size
            current_brush_size = max(current_brush_size - 2, config.MIN_BRUSH_THICKNESS)
        elif key == ord('h') or key == ord('H'): # Toggle hand skeleton
            show_hand_skeleton = not show_hand_skeleton

    # Cleanup
    cam.release()
    cv2.destroyAllWindows()
    print("Exited cleanly.")

if __name__ == "__main__":
    main()
