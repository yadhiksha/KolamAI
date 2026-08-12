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
close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
img_copy = cv2.morphologyEx(img_copy, cv2.MORPH_CLOSE, close_kernel)

h, w = img_copy.shape

for dot in dots:
    cx_val = int(round(dot["x"]))
    cy_val = int(round(dot["y"]))
    r_val = dot.get("radius", 6.0) or 6.0
    limit_dist = r_val * 1.3
    
    start_pt = None
    best_d = float('inf')
    for dy in [-1, 0, 1]:
        for dx in [-1, 0, 1]:
            nx, ny = cx_val + dx, cy_val + dy
            if 0 <= nx < w and 0 <= ny < h and img_copy[ny, nx] == 255:
                d = dx*dx + dy*dy
                if d < best_d:
                    best_d = d
                    start_pt = (nx, ny)
                    
    if start_pt is not None:
        queue = [start_pt]
        visited = {start_pt}
        dot_pixels = []
        
        while queue:
            curr_x, curr_y = queue.pop(0)
            dot_pixels.append((curr_x, curr_y))
            
            for dx, dy in [(-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)]:
                nx, ny = curr_x + dx, curr_y + dy
                if 0 <= nx < w and 0 <= ny < h:
                    if (nx, ny) not in visited and img_copy[ny, nx] == 255:
                        dist = math.sqrt((nx - dot["x"])**2 + (ny - dot["y"])**2)
                        if dist <= limit_dist:
                            visited.add((nx, ny))
                            queue.append((nx, ny))
                            
        for px, py in dot_pixels:
            img_copy[py, px] = 0
            
    cv2.circle(img_copy, (cx_val, cy_val), 3, 0, -1)

# Skeletonize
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

num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(skel)

for i in range(1, num_labels):
    area = stats[i, cv2.CC_STAT_AREA]
    if area >= 15:
        cx, cy = centroids[i]
        print(f"Skeleton Component {i}: area={area}, center=({cx:.2f}, {cy:.2f})")
