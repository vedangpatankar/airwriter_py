import cv2
import numpy as np

# Create a dark gray/black background (256x256)
img = np.full((256, 256, 4), [20, 20, 20, 255], dtype=np.uint8)

# Center and dimensions for a sleek triangle (like Nvidia play button or AirWriting shape)
pts = np.array([
    [70, 50],
    [70, 206],
    [200, 128]
], np.int32)
pts = pts.reshape((-1, 1, 2))

# Draw solid neon green triangle
cv2.fillPoly(img, [pts], (0, 185, 118, 255))

# Add a sleek accent border
cv2.polylines(img, [pts], True, (50, 255, 150, 255), thickness=4)

cv2.imwrite("icon.png", img)
print("Icon generated successfully!")
