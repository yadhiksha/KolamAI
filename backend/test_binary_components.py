import cv2
import numpy as np
from services.dot_detector import DotDetector

img = cv2.imread("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary_img = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

detection = DotDetector.detect_dots(binary_img)
dots = detection["dots"]

img_copy = binary_img.copy()
# Erase dots
for dot in dots:
    cx_val = int(round(dot["x"]))
    cy_val = int(round(dot["y"]))
    cv2.circle(img_copy, (cx_val, cy_val), 3, 0, -1)

# Find connected components in the binary image
num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(img_copy)
large_components = 0
for i in range(1, num_labels):
    area = stats[i, cv2.CC_STAT_AREA]
    if area >= 50:
        large_components += 1
        print(f"Binary component {i}: area={area}, center={centroids[i]}")
        
print(f"Total binary components: {num_labels}, large ones (area >= 50): {large_components}")
cv2.imwrite("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/binary_no_dots.png", img_copy)
