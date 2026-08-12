import cv2
import numpy as np
import math
from collections import defaultdict

img = cv2.imread("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary_img = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

# Detect dots
from services.dot_detector import DotDetector
detection = DotDetector.detect_dots(binary_img)
dots = detection["dots"]

img_copy = binary_img.copy()
close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
img_copy = cv2.morphologyEx(img_copy, cv2.MORPH_CLOSE, close_kernel)

h, w = img_copy.shape

for dot in dots:
    cx_val = int(round(dot["x"]))
    cy_val = int(round(dot["y"]))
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

# Clean by components
num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(skel)
clean_skel = np.zeros(skel.shape, dtype=np.uint8)

for i in range(1, num_labels):
    area = stats[i, cv2.CC_STAT_AREA]
    if area >= 120:
        clean_skel[labels == i] = 255

y_indices, x_indices = np.where(clean_skel == 255)
pixels = set(zip(x_indices, y_indices))

def get_neighbors(p, p_set):
    px, py = p
    candidates = [
        (px - 1, py - 1), (px, py - 1), (px + 1, py - 1),
        (px - 1, py),                   (px + 1, py),
        (px - 1, py + 1), (px, py + 1), (px + 1, py + 1)
    ]
    return [c for c in candidates if c in p_set]

# Spur pruning
def prune_skeleton(pixels_set, threshold=10):
    pixels_set = set(pixels_set)
    while True:
        endpoints = [p for p in pixels_set if len(get_neighbors(p, pixels_set)) == 1]
        if not endpoints:
            break
        spurs_removed = False
        for start in endpoints:
            path = [start]
            visited = {start}
            current = start
            while True:
                neighbors = get_neighbors(current, pixels_set)
                unvisited = [n for n in neighbors if n not in visited]
                if not unvisited:
                    break
                if len(neighbors) > 2:
                    break
                next_p = unvisited[0]
                path.append(next_p)
                visited.add(next_p)
                current = next_p
            if len(path) < threshold:
                for p in path[:-1]:
                    pixels_set.discard(p)
                spurs_removed = True
        if not spurs_removed:
            break
    return pixels_set

pixels = prune_skeleton(pixels, threshold=10)

# Build topological graph of segments
degrees = {p: len(get_neighbors(p, pixels)) for p in pixels}
vertices = {p for p in pixels if degrees[p] != 2}

# For tracing segments, keep track of visited pixels
visited_pixels = set()
segments = []

# Find all segments connecting vertices
for v in vertices:
    neighbors = get_neighbors(v, pixels)
    for n in neighbors:
        edge_key = (min(v, n), max(v, n))
        if edge_key in visited_pixels:
            continue
            
        path = [v, n]
        visited_pixels.add(edge_key)
        current = n
        
        while current not in vertices:
            curr_neighbors = get_neighbors(current, pixels)
            unvisited = [cn for cn in curr_neighbors if (min(current, cn), max(current, cn)) not in visited_pixels]
            if not unvisited:
                break
            next_p = unvisited[0]
            path.append(next_p)
            visited_pixels.add((min(current, next_p), max(current, next_p)))
            current = next_p
            
        segments.append({
            "endpoints": (v, current),
            "points": path
        })

print(f"Number of topological vertices: {len(vertices)}")
print(f"Number of topological segments (edges): {len(segments)}")
