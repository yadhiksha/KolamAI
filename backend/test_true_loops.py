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

# Remove the dots from the binary image using a slightly larger radius to ensure they are fully removed,
# but not too large to touch the curves. Since we CLOSE the image first, let's do closing first.
close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
img_copy = cv2.morphologyEx(img_copy, cv2.MORPH_CLOSE, close_kernel)

# Erase dots with radius = dot.radius - 1.0 (to be safe and remove dot completely)
for dot in dots:
    cx_val = int(round(dot["x"]))
    cy_val = int(round(dot["y"]))
    r_val = dot.get("radius", 6.0) or 6.0
    # Erase circle of radius r_val - 1.0
    erase_r = int(max(3, round(r_val - 1.5)))
    cv2.circle(img_copy, (cx_val, cy_val), erase_r, 0, -1)

# Find connected components on the closed and dot-erased image
num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(img_copy)

true_components = []
for i in range(1, num_labels):
    area = stats[i, cv2.CC_STAT_AREA]
    cx, cy = centroids[i]
    
    # We filter out small noise and dot rings
    # For a real loop, area is usually large (area >= 200)
    if area >= 180:
        true_components.append(i)
        print(f"True loop Component {i}: area={area}, center=({cx:.2f}, {cy:.2f})")

print(f"Number of true loops found: {len(true_components)}")
