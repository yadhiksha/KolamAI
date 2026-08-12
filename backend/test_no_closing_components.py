import cv2
import numpy as np
import math
from services.dot_detector import DotDetector

img = cv2.imread("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary_img = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

detection = DotDetector.detect_dots(binary_img)
dots = detection["dots"]

img_copy = binary_img.copy()

# Erase dots directly on binary image (no closing)
for dot in dots:
    cx_val = int(round(dot["x"]))
    cy_val = int(round(dot["y"]))
    r_val = dot.get("radius", 6.0) or 6.0
    erase_r = int(max(3, round(r_val - 1.5)))
    cv2.circle(img_copy, (cx_val, cy_val), erase_r, 0, -1)

num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(img_copy)

true_components = []
for i in range(1, num_labels):
    area = stats[i, cv2.CC_STAT_AREA]
    cx, cy = centroids[i]
    if area >= 100: # Any real loop has area >= 100
        true_components.append(i)
        print(f"True loop Component {i}: area={area}, center=({cx:.2f}, {cy:.2f})")

print(f"Number of true loops found: {len(true_components)}")
