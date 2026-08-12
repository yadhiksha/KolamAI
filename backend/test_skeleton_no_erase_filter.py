import cv2
import numpy as np
import math
from services.dot_detector import DotDetector
from services.line_tracer import LineTracer
from services.grid_analyzer import GridAnalyzer

img = cv2.imread("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary_img = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

detection = DotDetector.detect_dots(binary_img)
dots = detection["dots"]

img_copy = binary_img.copy()
if len(img_copy.shape) == 3:
    img_copy = cv2.cvtColor(img_copy, cv2.COLOR_BGR2GRAY)
_, img_copy = cv2.threshold(img_copy, 127, 255, cv2.THRESH_BINARY)

# Morphological closing to keep curves closed and solid
close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
img_copy = cv2.morphologyEx(img_copy, cv2.MORPH_CLOSE, close_kernel)

# Do NOT erase dots! Just skeletonize!
skel = np.zeros(img_copy.shape, dtype=np.uint8)
element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
while True:
    eroded = cv2.erode(img_copy, element)
    temp = cv2.dilate(eroded, element)
    temp = cv2.subtract(img_copy, temp)
    skel = cv2.bitwise_or(skel, temp)
    img_copy = eroded.copy()
    if cv2.countNonZero(img_copy) == 0:
        break

# Let's clean up the skeleton by components
num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(skel)

clean_skel = np.zeros(skel.shape, dtype=np.uint8)
large_components_count = 0

for i in range(1, num_labels):
    area = stats[i, cv2.CC_STAT_AREA]
    cx, cy = centroids[i]
    
    # Check if this component is close to any dot center
    is_dot = False
    for dot in dots:
        dist = math.sqrt((cx - dot["x"])**2 + (cy - dot["y"])**2)
        # If it is extremely close to a dot center and has small area, it's a dot!
        if dist < 8.0 and area < 15:
            is_dot = True
            break
            
    if not is_dot and area >= 8:
        # Keep this component in clean_skel
        clean_skel[labels == i] = 255
        large_components_count += 1

print(f"Original skeleton components: {num_labels}")
print(f"Cleaned skeleton large components: {large_components_count}")

# Check how many connected components are left in clean_skel
num_labels_clean, _, _, _ = cv2.connectedComponentsWithStats(clean_skel)
print(f"Number of components in cleaned skeleton: {num_labels_clean}")
cv2.imwrite("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/clean_skel.png", clean_skel)
