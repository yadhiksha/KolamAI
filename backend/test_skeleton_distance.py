import cv2
import numpy as np
import math
from services.dot_detector import DotDetector

img = cv2.imread("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary_img = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

detection = DotDetector.detect_dots(binary_img)
dots = detection["dots"]

# Morphological closing to keep curves closed and solid
close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
binary_closed = cv2.morphologyEx(binary_img, cv2.MORPH_CLOSE, close_kernel)

# Compute distance transform
dist = cv2.distanceTransform(binary_closed, cv2.DIST_L2, 5)

# Extract ridges: a pixel is a ridge if it is a local maximum in its 3x3 neighborhood
# We can do this by dilating the distance transform and finding pixels where dist == dilated_dist
dist_dilated = cv2.dilate(dist, cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3)))
ridges = np.zeros(dist.shape, dtype=np.uint8)
ridges[(dist == dist_dilated) & (dist > 1.2)] = 255

# Clean up dots from ridges
num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(ridges)
clean_ridges = np.zeros(ridges.shape, dtype=np.uint8)
large_components = 0

for i in range(1, num_labels):
    area = stats[i, cv2.CC_STAT_AREA]
    cx, cy = centroids[i]
    
    is_dot = False
    for dot in dots:
        d = math.sqrt((cx - dot["x"])**2 + (cy - dot["y"])**2)
        if d < 8.0 and area < 15:
            is_dot = True
            break
            
    if not is_dot and area >= 8:
        clean_ridges[labels == i] = 255
        large_components += 1

print(f"Distance transform ridge components: {num_labels}")
print(f"Cleaned ridges large components: {large_components}")
cv2.imwrite("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/clean_ridges.png", clean_ridges)
