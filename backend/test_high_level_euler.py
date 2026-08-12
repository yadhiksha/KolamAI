import cv2
import numpy as np
import math
from collections import defaultdict
from services.dot_detector import DotDetector

img = cv2.imread("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary_img = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

detection = DotDetector.detect_dots(binary_img)
dots = detection["dots"]

img_copy = binary_img.copy()
close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
img_copy = cv2.morphologyEx(img_copy, cv2.MORPH_CLOSE, close_kernel)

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

# Connected components in the skeleton
num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(skel)

raw_paths_all = []

for label in range(1, num_labels):
    area = stats[label, cv2.CC_STAT_AREA]
    if area < 120:
        continue
        
    comp_pixels = set((x, y) for y, x in np.argwhere(labels == label))
    
    def get_neighbors(p, p_set):
        px, py = p
        candidates = [
            (px - 1, py - 1), (px, py - 1), (px + 1, py - 1),
            (px - 1, py),                   (px + 1, py),
            (px - 1, py + 1), (px, py + 1), (px + 1, py + 1)
        ]
        return [c for c in candidates if c in p_set]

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

    pixels = prune_skeleton(comp_pixels, threshold=10)
    if not pixels:
        continue
        
    degrees = {p: len(get_neighbors(p, pixels)) for p in pixels}
    max_visits = {p: 2 if degrees[p] > 2 else 1 for p in pixels}
    visit_count = {p: 0 for p in pixels}

    raw_paths = []

    def get_next_start():
        for p in sorted(list(pixels)):
            if degrees[p] == 1 and visit_count[p] < max_visits[p]:
                return p
        for p in sorted(list(pixels)):
            if degrees[p] == 2 and visit_count[p] < max_visits[p]:
                return p
        for p in sorted(list(pixels)):
            if visit_count[p] < max_visits[p]:
                return p
        return None

    while True:
        start = get_next_start()
        if start is None:
            break
            
        path = [start]
        visit_count[start] += 1
        current = start
        direction = None
        
        while True:
            neighbors = get_neighbors(current, pixels)
            candidates = [n for n in neighbors if visit_count[n] < max_visits[n]]
            if not candidates:
                break
                
            selected = None
            if len(candidates) == 1 or direction is None:
                selected = candidates[0]
            else:
                max_dot = -2.0
                for cand in candidates:
                    dx = cand[0] - current[0]
                    dy = cand[1] - current[1]
                    dist = math.sqrt(dx*dx + dy*dy)
                    if dist > 0:
                        ux = dx / dist
                        uy = dy / dist
                        dot_val = direction[0] * ux + direction[1] * uy
                        if dot_val > max_dot:
                            max_dot = dot_val
                            selected = cand
                if selected is None:
                    selected = candidates[0]
                    
            dx = selected[0] - current[0]
            dy = selected[1] - current[1]
            dist = math.sqrt(dx*dx + dy*dy)
            if dist > 0:
                ux, uy = dx / dist, dy / dist
                if direction is None:
                    direction = (ux, uy)
                else:
                    ndx = direction[0] * 0.3 + ux * 0.7
                    ndy = direction[1] * 0.3 + uy * 0.7
                    nlen = math.sqrt(ndx*ndx + ndy*ndy)
                    if nlen > 1e-3:
                        direction = (ndx / nlen, ndy / nlen)
                        
            path.append(selected)
            visit_count[selected] += 1
            current = selected
            
            if len(path) > 6:
                dist_to_start = math.sqrt((current[0] - start[0])**2 + (current[1] - start[1])**2)
                if dist_to_start < 2.0:
                    break
                    
        if len(path) >= 12:
            raw_paths.append(path)
            
    raw_paths_all.append(raw_paths)

print(f"Total components found: {len(raw_paths_all)}")
for idx, paths in enumerate(raw_paths_all):
    print(f"Component {idx}: {len(paths)} raw paths")
