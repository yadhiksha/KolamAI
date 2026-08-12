import cv2
import numpy as np
import math
from services.dot_detector import DotDetector
from services.line_tracer import LineTracer
from services.grid_analyzer import GridAnalyzer
from services.kolam_stroke_generator import KolamStrokeGenerator

img = cv2.imread("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary_img = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

detection = DotDetector.detect_dots(binary_img)
grid_analysis = GridAnalyzer.analyze(detection["dots"])
tracing_result = LineTracer.trace_connections(binary_img, detection["dots"], grid_analysis)
dots = tracing_result["nodes"]
edges = tracing_result["edges"]

# Let's inspect raw_paths inside KolamStrokeGenerator.generate_strokes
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

print(f"Number of raw_paths: {len(raw_paths)}")

# Chain paths properly by expanding the current stroke!
completed_strokes = []
pool = list(raw_paths)
if pool:
    pool.sort(key=len, reverse=True)
    current_stroke = list(pool.pop(0))
    
    while pool:
        end_pt = current_stroke[-1]
        start_pt = current_stroke[0]
        
        best_idx = -1
        best_dist = float('inf')
        reverse_best = False
        append_to_end = True
        
        for idx, path in enumerate(pool):
            # Check end of current_stroke to start of path
            d_end_start = math.sqrt((end_pt[0] - path[0][0])**2 + (end_pt[1] - path[0][1])**2)
            if d_end_start < best_dist:
                best_dist = d_end_start
                best_idx = idx
                reverse_best = False
                append_to_end = True
                
            # Check end of current_stroke to end of path (reversing path)
            d_end_end = math.sqrt((end_pt[0] - path[-1][0])**2 + (end_pt[1] - path[-1][1])**2)
            if d_end_end < best_dist:
                best_dist = d_end_end
                best_idx = idx
                reverse_best = True
                append_to_end = True
                
            # Check start of current_stroke to start of path (reversing path and prepending)
            d_start_start = math.sqrt((start_pt[0] - path[0][0])**2 + (start_pt[1] - path[0][1])**2)
            if d_start_start < best_dist:
                best_dist = d_start_start
                best_idx = idx
                reverse_best = True
                append_to_end = False
                
            # Check start of current_stroke to end of path (prepending path)
            d_start_end = math.sqrt((start_pt[0] - path[-1][0])**2 + (start_pt[1] - path[-1][1])**2)
            if d_start_end < best_dist:
                best_dist = d_start_end
                best_idx = idx
                reverse_best = False
                append_to_end = False
                
        # Let's print the merge action
        print(f"Nearest path idx={best_idx} dist={best_dist:.2f} pixels, reverse={reverse_best}, append={append_to_end}")
        
        # Merge it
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
                
    completed_strokes.append(current_stroke)

print(f"Chained into {len(completed_strokes)} strokes!")
