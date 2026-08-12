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
grid_analysis = GridAnalyzer.analyze(detection["dots"])
tracing_result = LineTracer.trace_connections(binary_img, detection["dots"], grid_analysis)
dots = tracing_result["nodes"]
edges = tracing_result["edges"]

# Preprocess and skeletonize
img_copy = binary_img.copy()
if len(img_copy.shape) == 3:
    img_copy = cv2.cvtColor(img_copy, cv2.COLOR_BGR2GRAY)
_, img_copy = cv2.threshold(img_copy, 127, 255, cv2.THRESH_BINARY)

close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
img_copy = cv2.morphologyEx(img_copy, cv2.MORPH_CLOSE, close_kernel)

for dot in dots:
    cx_val = int(round(dot["x"]))
    cy_val = int(round(dot["y"]))
    r_val = dot.get("radius", 6.0) or 6.0
    erase_r = int(max(3, round(r_val - 2.0)))
    cv2.circle(img_copy, (cx_val, cy_val), erase_r, 0, -1)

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

y_indices, x_indices = np.where(skel == 255)
pixels = set(zip(x_indices, y_indices))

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

pixels = prune_skeleton(pixels, threshold=10)

# Build transition graph
adjacency = {}
for p in pixels:
    adjacency[p] = get_neighbors(p, pixels)

# Collect all undirected edges
edges_set = set()
for p1 in pixels:
    for p2 in adjacency[p1]:
        edges_set.add((min(p1, p2), max(p1, p2)))

visited_edges = set()
raw_paths = []

def get_next_start_node():
    # Endpoints of unvisited edges first
    for p in sorted(list(pixels)):
        unvisited_neighbors = [n for n in adjacency[p] if (min(p, n), max(p, n)) not in visited_edges]
        if len(unvisited_neighbors) == 1:
            return p
    # Degree 2 unvisited next
    for p in sorted(list(pixels)):
        unvisited_neighbors = [n for n in adjacency[p] if (min(p, n), max(p, n)) not in visited_edges]
        if len(unvisited_neighbors) == 2:
            return p
    # Any node with unvisited edges
    for p in sorted(list(pixels)):
        unvisited_neighbors = [n for n in adjacency[p] if (min(p, n), max(p, n)) not in visited_edges]
        if len(unvisited_neighbors) > 0:
            return p
    return None

while True:
    start = get_next_start_node()
    if start is None:
        break
        
    path = [start]
    current = start
    direction = None
    
    while True:
        neighbors = adjacency[current]
        candidates = [n for n in neighbors if (min(current, n), max(current, n)) not in visited_edges]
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
                
        # Update direction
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
                    
        visited_edges.add((min(current, selected), max(current, selected)))
        path.append(selected)
        current = selected
        
    if len(path) >= 5: # keep paths of reasonable length
        raw_paths.append(path)

print(f"Number of raw_paths: {len(raw_paths)}")

# Chain them
completed_strokes = []
pool = list(raw_paths)
if pool:
    pool.sort(key=len, reverse=True)
    current_stroke = list(pool.pop(0))
    
    # Use 45 pixels threshold (about 2.5 * average dot spacing)
    merge_threshold = 45.0
    
    while pool:
        end_pt = current_stroke[-1]
        start_pt = current_stroke[0]
        
        best_idx = -1
        best_dist = float('inf')
        reverse_best = False
        append_to_end = True
        
        for idx, path in enumerate(pool):
            d_end_start = math.sqrt((end_pt[0] - path[0][0])**2 + (end_pt[1] - path[0][1])**2)
            if d_end_start < best_dist:
                best_dist = d_end_start
                best_idx = idx
                reverse_best = False
                append_to_end = True
                
            d_end_end = math.sqrt((end_pt[0] - path[-1][0])**2 + (end_pt[1] - path[-1][1])**2)
            if d_end_end < best_dist:
                best_dist = d_end_end
                best_idx = idx
                reverse_best = True
                append_to_end = True
                
            d_start_start = math.sqrt((start_pt[0] - path[0][0])**2 + (start_pt[1] - path[0][1])**2)
            if d_start_start < best_dist:
                best_dist = d_start_start
                best_idx = idx
                reverse_best = True
                append_to_end = False
                
            d_start_end = math.sqrt((start_pt[0] - path[-1][0])**2 + (start_pt[1] - path[-1][1])**2)
            if d_start_end < best_dist:
                best_dist = d_start_end
                best_idx = idx
                reverse_best = False
                append_to_end = False
                
        if best_dist < merge_threshold:
            best_path = pool.pop(best_idx)
            if append_to_end:
                if reverse_best:
                    current_stroke.extend(best_path[::-1][1:])
                else:
                    current_stroke.extend(best_path[1:])
            else:
                if reverse_best:
                    current_stroke = best_path[::-1] + current_stroke[1:]
                else:
                    current_stroke = best_path + current_stroke[1:]
        else:
            completed_strokes.append(current_stroke)
            pool.sort(key=len, reverse=True)
            current_stroke = list(pool.pop(0))
            
    completed_strokes.append(current_stroke)

print(f"Total strokes generated: {len(completed_strokes)}")
