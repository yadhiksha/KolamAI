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

# Erase dots with a fixed small radius of 3 pixels
for dot in dots:
    cx_val = int(round(dot["x"]))
    cy_val = int(round(dot["y"]))
    cv2.circle(img_copy, (cx_val, cy_val), 3, 0, -1)

num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(img_copy)

true_components = []
for i in range(1, num_labels):
    area = stats[i, cv2.CC_STAT_AREA]
    cx, cy = centroids[i]
    if area >= 150: # Real loops have area >= 150
        true_components.append(i)
        print(f"True loop Component {i}: area={area}, center=({cx:.2f}, {cy:.2f})")

print(f"Number of true loops found: {len(true_components)}")
