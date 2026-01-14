# Air Writing Virtual Whiteboard ✍️ (Clean Architecture)

A professional, modular Python application that turns your webcam into a virtual whiteboard. Write in the air with your finger!

## 🚀 Features

- **Real-time Air Writing**: Use your index finger to draw.
- **Gesture Control**: Intuitive gestures for writing, hovering, erasing, and color changing.
- **Smooth Drawing**: Bezier curve interpolation for clean, professional-looking strokes.
- **Save Drawings**: Export your artwork to PNG files with timestamps.
- **Adjustable Brush Size**: Change brush thickness on-the-fly with keyboard shortcuts.
- **Visual Feedback**: Real-time cursor and mode indicators.
- **Color Palette**: 7 vibrant colors with visual color bar.
- **Toggle Hand Skeleton**: Hide/show hand landmarks for cleaner presentation.
- **Clean Architecture**: Modular code separated into logical components (`camera`, `tracker`, `gestures`, `canvas`).
- **Configurable**: Easy configuration via `config.py`.

## 📦 Installation

1. **Clone/Download** this repository.
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: Requires Python 3.9+*

## 🎮 How to Run

Run the application from the project root:

```bash
python main.py
```

## ✋ Hand Gestures
The application uses **MediaPipe** to detect your hand. Ensure good lighting!

| Mode | Gesture Description | Visual Indicator |
|------|---------------------|------------------|
| **WRITE** ✏️ | **Index Finger UP** (pointing). | **Color Circle** on fingertip |
| **MOVE** ✋ | **Index + Middle UP** (Peace Sign ✌️). Cursor moves without drawing. | **Grey Cursor** + "MOVE" text |
| **ERASE** 🧹 | **Open Palm** (All 5 Fingers UP). Erases content under palm. | **White Outline Circle** + "ERASING" text |
| **COLOR** 🎨 | **OK Sign 👌** (Thumb + Index touching). Cycles through colors. | **"OK! COLOR CHANGE"** text |
| **IDLE** 😴 | Fist or other poses. | **Grey Cursor** |

## ⌨️ Keyboard Shortcuts

| Key | Action | Description |
|-----|--------|-------------|
| **S** | Save Drawing | Saves current canvas to timestamped PNG file |
| **+** / **=** | Increase Brush | Increases brush size (max 30px) |
| **-** / **_** | Decrease Brush | Decreases brush size (min 3px) |
| **H** | Toggle Hand Skeleton | Show/hide hand landmark visualization |
| **ESC** | Exit | Close the application |

## 🛠️ Project Structure

- `airwriter/`
  - `main.py`: The application loop.
  - `camera.py`: Webcam abstraction.
  - `hand_tracker.py`: Wrapper for MediaPipe Hands.
  - `gestures.py`: Logic to decode hand signs into actions.
  - `canvas.py`: drawing buffer management.
  - `config.py`: Global settings (colors, resolution).

## 🔧 Troubleshooting

- **Camera not opening?** Check `CAMERA_ID` in `airwriter/config.py`. Try changing it to `1` if you have multiple cameras.
- **Laggy performance?** Ensure you are in a well-lit room. MediaPipe requires CPU power; close other heavy apps.

## 🔮 Future Improvements

- Add color selection via virtual buttons on screen.
- Save drawing to image file.
- Add "Eraser" gesture (e.g., fist).

---
Created by your friendly Senior Python Architect.
