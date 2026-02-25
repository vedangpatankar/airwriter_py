# Air Writing Pro - Broadcast ✍️🎥

A ridiculously fast, zero-lag, professional Python application that turns your webcam into a virtual whiteboard studio. Write in the air with your finger and broadcast it live to Google Meet, Zoom, or Teams via OBS!

![Air Writing Pro Broadcast](icon.png)

## 🚀 Pro Features

- **OBS Virtual Camera Integration**: Beams your drawing session directly into video conferencing apps seamlessly.
- **Zero-Lag CPU Optimization**: Aggressive multi-threading and sub-pixel anti-aliasing interpolation provide flawless, buttery-smooth strokes no matter how fast you draw.
- **NVIDIA Broadcast-Style UI**: Sleek, fully interactive dark-mode Control Panel with a splash screen, toggles, and color sliders wrapped in modern Material UI.
- **Infinite Canvas (Pan & Zoom)**: Grab the canvas with a fist and move it around, or use two hands to pinch-to-zoom in and out of an endless 4000x3000 workspace!
- **Auto-Shape Recognition Engine**: Draw a messy circle, rectangle, or triangle in the air, and the AI will auto-snap it into a perfect geometric shape.
- **Transparent Screen Capture**: Disable your camera background and secretly capture your PC monitor. Draw diagrams transparently over your live software presentations!
- **True Multi-Hand Support**: Symmetrical two-hand processing allows you to draw with both hands simultaneously (Toggleable).
- **Export & Import Workspaces**: Save your drawing session offline as a PNG project and load it back midway through a lecture.

## 📦 Installation

1. **Clone/Download** this repository.
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: Requires Python 3.9+*
3. **Hardware Requirement (For Broadcasting)**: Install **OBS Studio** and start the "Virtual Camera" inside OBS at least once to install the driver.

## 🎮 How to Run

Launch the background AI engine and Control Panel:

```bash
python main.py
```

## ✋ Advanced Hand Gestures
The application uses **MediaPipe** to track your joints with extreme precision. 

| Gesture Name | Hand Pose | Effect |
|--------------|-----------|--------|
| **WRITE** ✏️ | **Index Finger UP** | Draws perfectly smooth strokes. |
| **HOVER** ✋ | **Index + Middle UP** (Peace Sign) | Moves the cursor around without drawing. |
| **ERASE** 🧹 | **3 Fingers UP** (Index, Middle, Ring) | Soft erodes strokes on the canvas. |
| **PAN / GRAB** ✊ | **Closed Fist** | Physically drags the infinite canvas around. |
| **ZOOM** 🔍 | **Two Fists (Pulling Apart)** | Scales the infinite universe up and down dynamically. |

## 🎛️ Control Panel Features

Instead of relying on clunky keyboard shortcuts, Air Writing Pro features a fully interactive GUI:
* **Air Drawing Engine**: Master switch to pause drawing detection if you are just talking using your hands during a meeting.
* **Auto-Shape Recognition**: Switch on to enable perfectly snapped shapes.
* **Two-Hand Core Processing**: Switch on to track BOTH hands simultaneously, or off to hyper-lock onto a single hand.
* **Transparent Screen Capture**: Flips your background from your physical room to your live computer screen.
* **Settings**: Dynamic stroke sliders, vivid color selections, and skeleton overlays.
* **Workspace**: Format, Import, Export, and Recenter viewport.

## 🛠️ Project Structure

- `airwriter/`
  - `main.py`: The multi-threaded application loop.
  - `gui.py`: The stunning NVIDIA-themed Control Panel (`customtkinter`).
  - `camera.py`: Asynchronous threaded webcam grabber.
  - `hand_tracker.py`: Modern MediaPipe Tasks AI engine.
  - `gestures.py`: Complex gesture mathematical decoding.
  - `canvas.py`: The massive 4000x3000 viewport handler.
  - `shared_state.py`: The bridge between the GPU loop and the GUI.
  - `config.py`: Global resolution settings and color palettes.

## 🔧 Troubleshooting

- **Crash on Merge?** It's completely handled natively! The engine will dynamically letterbox/pillarbox any bizarre resolution your webcam throws at it.
- **Camera not opening?** Check `CAMERA_ID = 0` in `airwriter/config.py`. Try changing it to `1` or `2`.
- **Screen Capture Lag?** Transparent capture uses `mss` and fast neighbour downscaling to guarantee 60fps local performance.

---
Created by Vedang Patankar.
