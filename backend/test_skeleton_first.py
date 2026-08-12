import cv2
import numpy as np
import math

img = cv2.imread("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/extracted_clean_original.png")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

# Detect dots
from services.dot_detector import DotDetector
detection = DotDetector.detect_dots(binary)
dots = detection["dots"]

# Skeletonize the binary image directly (WITH DOTS!)
skel = np.zeros(binary.shape, dtype=np.uint8)
img_copy = binary.copy()
element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
while True:
    eroded = cv2.erode(img_copy, element)
    temp = cv2.dilate(eroded, element)
    temp = cv2.subtract(img_copy, temp)
    skel = cv2.bitwise_or(skel, temp)
    img_copy = eroded.copy()
    if cv2.countNonZero(img_copy) == 0:
        break

# Clean skeleton copy
clean_skel = skel.copy()

# For each dot, erase skeleton pixels inside its radius + 1
for dot in dots:
    cx, cy = dot["x"], dot["y"]
    r = dot.get("radius", 6.0) or 6.0
    # Erase circle of radius r + 1.0
    cv2.circle(clean_skel, (int(round(cx)), int(round(cy))), int(round(r + 1.0)), 0, -1)

# Find connected components on clean_skel
num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(clean_skel)
large_components = [i for i in range(1, num_labels) if stats[i, cv2.CC_STAT_AREA] >= 40]

print(f"Skeleton-first approach: total components={num_labels-1}, large components (area>=40)={len(large_components)}")

# Save skeleton image
skel_vis = np.zeros((clean_skel.shape[0], clean_skel.shape[1], 3), dtype=np.uint8)
skel_vis[clean_skel == 255] = [255, 255, 255]
for idx, label in enumerate(large_components):
    color = [(idx*50)%256, (idx*80)%256, (idx*120 + 100)%256]
    skel_vis[labels == label] = color
    
cv2.imwrite("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/skel_first.png", skel_vis)
