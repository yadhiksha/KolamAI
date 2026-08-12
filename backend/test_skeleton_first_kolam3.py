import cv2
import numpy as np

img = cv2.imread("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

# Test with 3x3 closing first (since kolam 3 is a hand-drawn photo, we use 3x3 closing to bridge gaps)
img_copy = binary.copy()
close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
img_copy = cv2.morphologyEx(img_copy, cv2.MORPH_CLOSE, close_kernel)

# Skeletonize first (with dots!)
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

# Prune dots from skeleton
from services.dot_detector import DotDetector
detection = DotDetector.detect_dots(binary)
dots = detection["dots"]
for dot in dots:
    cx_val = int(round(dot["x"]))
    cy_val = int(round(dot["y"]))
    cv2.circle(skel, (cx_val, cy_val), 3, 0, -1)

# Group components
num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(skel)
large_components = [i for i in range(1, num_labels) if stats[i, cv2.CC_STAT_AREA] >= 120]

print(f"Kolam 3 skeleton-first: total components={num_labels-1}, large components (area>=120)={len(large_components)}")
