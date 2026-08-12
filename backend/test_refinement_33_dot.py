import cv2
import numpy as np
import math
from collections import defaultdict
from services.dot_detector import DotDetector

img = cv2.imread("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/extracted_clean_original.png")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

detection = DotDetector.detect_dots(binary)
dots = detection["dots"]

img_copy = binary.copy()
# Use no closing
close_size = 1
if close_size > 1:
    close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_size, close_size))
    img_copy = cv2.morphologyEx(img_copy, cv2.MORPH_CLOSE, close_kernel)
    
# Erase dots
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

all_strokes = []

for label in range(1, num_labels):
    area = stats[label, cv2.CC_STAT_AREA]
    # Filter threshold: 60 for the smaller image size
    if area < 60:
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
            
    if not raw_paths:
        continue
        
    # Eulerian Chaining
    pts = []
    for p in raw_paths:
        pts.append(p[0])
        pts.append(p[-1])
        
    vertices_list = []
    for pt in pts:
        found = False
        for v in vertices_list:
            d = math.sqrt((pt[0] - v[0][0])**2 + (pt[1] - v[0][1])**2)
            if d < 12.0:
                v.append(pt)
                found = True
                break
        if not found:
            vertices_list.append([pt])
            
    v_coords = []
    for v in vertices_list:
        xs = [p[0] for p in v]
        ys = [p[1] for p in v]
        v_coords.append((sum(xs)/len(v), sum(ys)/len(v)))
        
    def get_vertex_id(pt):
        best_idx = 0
        best_d = float('inf')
        for idx, vc in enumerate(v_coords):
            d = math.sqrt((pt[0] - vc[0])**2 + (pt[1] - vc[1])**2)
            if d < best_d:
                best_d = d
                best_idx = idx
        return best_idx

    G = defaultdict(list)
    edge_count = len(raw_paths)
    for i, path in enumerate(raw_paths):
        u = get_vertex_id(path[0])
        v = get_vertex_id(path[-1])
        G[u].append({"to": v, "id": i, "is_virtual": False, "path": path})
        G[v].append({"to": u, "id": i, "is_virtual": False, "path": path[::-1]})
        
    odd_vertices = [u for u in G if len(G[u]) % 2 == 1]
    
    virtual_edge_id = edge_count
    virtual_edges = []
    if len(odd_vertices) > 2:
        for i in range(0, len(odd_vertices), 2):
            u = odd_vertices[i]
            v = odd_vertices[i+1]
            G[u].append({"to": v, "id": virtual_edge_id, "is_virtual": True})
            G[v].append({"to": u, "id": virtual_edge_id, "is_virtual": True})
            virtual_edges.append((u, v, virtual_edge_id))
            virtual_edge_id += 1
    elif len(odd_vertices) == 2:
        u = odd_vertices[0]
        v = odd_vertices[1]
        G[u].append({"to": v, "id": virtual_edge_id, "is_virtual": True})
        G[v].append({"to": u, "id": virtual_edge_id, "is_virtual": True})
        virtual_edges.append((u, v, virtual_edge_id))
        virtual_edge_id += 1
        
    used_edges = set()
    def get_unused_edge(u):
        for edge in G[u]:
            if edge["id"] not in used_edges:
                return edge
        return None
        
    start_v = list(G.keys())[0] if G else 0
    curr_path = [start_v]
    circuit = []
    while curr_path:
        u = curr_path[-1]
        edge = get_unused_edge(u)
        if edge:
            used_edges.add(edge["id"])
            curr_path.append(edge["to"])
            circuit.append(edge)
        else:
            curr_path.pop()
            
    comp_strokes = []
    current_stroke = []
    for edge in circuit:
        if edge["is_virtual"]:
            if current_stroke:
                comp_strokes.append(current_stroke)
                current_stroke = []
        else:
            path_pts = edge["path"]
            if not current_stroke:
                current_stroke = list(path_pts)
            else:
                d1 = math.sqrt((current_stroke[-1][0] - path_pts[0][0])**2 + (current_stroke[-1][1] - path_pts[0][1])**2)
                d2 = math.sqrt((current_stroke[-1][0] - path_pts[-1][0])**2 + (current_stroke[-1][1] - path_pts[-1][1])**2)
                if d2 < d1:
                    current_stroke.extend(path_pts[::-1][1:])
                else:
                    current_stroke.extend(path_pts[1:])
    if current_stroke:
        comp_strokes.append(current_stroke)
        
    all_strokes.extend(comp_strokes)

print(f"Strokes generated: {len(all_strokes)}")
