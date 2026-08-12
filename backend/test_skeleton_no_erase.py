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

# Skeletonize without erasing dots
img_copy = binary_img.copy()
if len(img_copy.shape) == 3:
    img_copy = cv2.cvtColor(img_copy, cv2.COLOR_BGR2GRAY)
_, img_copy = cv2.threshold(img_copy, 127, 255, cv2.THRESH_BINARY)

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

# Find connected components in the skeleton
num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(skel)
print(f"Number of components in skeleton: {num_labels}")

# For each component, check if it contains a dot or is close to a dot
# Let's see if we can identify components that correspond to the dots
for i in range(1, num_labels):
    area = stats[i, cv2.CC_STAT_AREA]
    cx, cy = centroids[i]
    print(f"Component {i}: area={area}, center=({cx:.2f}, {cy:.2f})")
