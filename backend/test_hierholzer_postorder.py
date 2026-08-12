import cv2
import numpy as np
import math
from collections import defaultdict
from services.dot_detector import DotDetector

img = cv2.imread("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

# Detect dots
detection = DotDetector.detect_dots(binary)
dots = detection["dots"]

# Spacings
xs = sorted(list(set([d["x"] for d in dots])))
diffs = [x2 - x1 for x1, x2 in zip(xs[:-1], xs[1:]) if x2 - x1 > 2.0]
avg_spacing = sum(diffs) / len(diffs) if diffs else 18.68

# 3x3 close
close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
img_copy = cv2.morphologyEx(binary.copy(), cv2.MORPH_CLOSE, close_kernel)

# Skeletonize
skel = np.zeros(img_copy.shape, dtype=np.uint8)
img_skel_copy = img_copy.copy()
element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
while True:
    eroded = cv2.erode(img_skel_copy, element)
    temp = cv2.dilate(eroded, element)
    temp = cv2.subtract(img_skel_copy, temp)
    skel = cv2.bitwise_or(skel, temp)
    img_skel_copy = eroded.copy()
    if cv2.countNonZero(img_skel_copy) == 0:
        break

# Erase dots scale-aware
for dot in dots:
    cx, cy = dot["x"], dot["y"]
    r = dot.get("radius", 6.0) or 6.0
    erase_r = max(2, int(round(r * 0.5)))
    cv2.circle(skel, (int(round(cx)), int(round(cy))), erase_r, 0, -1)

# Group components
num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(skel)

all_strokes = []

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

    # Scale-aware spur pruning threshold
    prune_threshold = max(5, int(round(avg_spacing * 0.5)))
    
    def prune_skeleton(pixels_set, threshold):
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

    pixels = prune_skeleton(comp_pixels, prune_threshold)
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
        
    # Build topological vertices
    pts = []
    for p in raw_paths:
        pts.append(p[0])
        pts.append(p[-1])
        
    vertices_list = []
    for pt in pts:
        found = False
        for v in vertices_list:
            d = math.sqrt((pt[0] - v[0][0])**2 + (pt[1] - v[0][1])**2)
            if d < max(15.0, avg_spacing * 0.7):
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

    # Adjacency list
    G = defaultdict(list)
    edge_count = len(raw_paths)
    for i, path in enumerate(raw_paths):
        u = get_vertex_id(path[0])
        v = get_vertex_id(path[-1])
        G[u].append({"to": v, "id": i, "is_virtual": False, "path": path})
        G[v].append({"to": u, "id": i, "is_virtual": False, "path": path[::-1]})
        
    odd_vertices = [u for u in G if len(G[u]) % 2 == 1]
    
    # Pair odd-degree vertices geometrically
    virtual_edge_id = edge_count
    odd_set = list(odd_vertices)
    while len(odd_set) > 1:
        u = odd_set.pop(0)
        best_idx = 0
        best_dist = float('inf')
        ux, uy = v_coords[u]
        for idx, v in enumerate(odd_set):
            vx, vy = v_coords[v]
            d = math.sqrt((ux - vx)**2 + (uy - vy)**2)
            if d < best_dist:
                best_dist = d
                best_idx = idx
        v = odd_set.pop(best_idx)
        G[u].append({"to": v, "id": virtual_edge_id, "is_virtual": True})
        G[v].append({"to": u, "id": virtual_edge_id, "is_virtual": True})
        virtual_edge_id += 1
        
    # Correct Hierholzer Traversal with backtracking (post-order) and direction awareness
    used_edges = set()
    
    def get_best_unused_edge(u, incoming_dir):
        candidates = []
        for edge in G[u]:
            if edge["id"] in used_edges:
                continue
            if edge["is_virtual"]:
                # Virtual edges have very low priority/score
                candidates.append((-2.0, edge))
            else:
                if incoming_dir is None:
                    # Default score is based on length
                    candidates.append((0.0, edge))
                else:
                    # Calculate direction of this edge leaving u
                    p_start = edge["path"][0]
                    p_next = edge["path"][1]
                    dx = p_next[0] - p_start[0]
                    dy = p_next[1] - p_start[1]
                    dlen = math.sqrt(dx*dx + dy*dy)
                    if dlen > 0:
                        ux, uy = dx / dlen, dy / dlen
                        dot = incoming_dir[0] * ux + incoming_dir[1] * uy
                        candidates.append((dot, edge))
                    else:
                        candidates.append((0.0, edge))
        if not candidates:
            return None
        # Sort by score in descending order
        candidates.sort(key=lambda x: x[0], reverse=True)
        return candidates[0][1]

    # Traversal stacks
    start_v = list(G.keys())[0] if G else 0
    curr_path = [start_v]
    curr_edges = []
    dir_stack = [None] # direction approaching each vertex in the stack
    
    circuit = [] # final circuit in post-order
    
    while curr_path:
        u = curr_path[-1]
        inc_dir = dir_stack[-1]
        
        edge = get_best_unused_edge(u, inc_dir)
        if edge:
            used_edges.add(edge["id"])
            curr_path.append(edge["to"])
            curr_edges.append(edge)
            
            # Compute direction for the next step
            if edge["is_virtual"]:
                next_dir = None
            else:
                p_prev = edge["path"][-2]
                p_end = edge["path"][-1]
                dx = p_end[0] - p_prev[0]
                dy = p_end[1] - p_prev[1]
                dlen = math.sqrt(dx*dx + dy*dy)
                next_dir = (dx/dlen, dy/dlen) if dlen > 0 else None
                
            dir_stack.append(next_dir)
        else:
            curr_path.pop()
            dir_stack.pop()
            if curr_edges:
                circuit.append(curr_edges.pop())
                
    circuit.reverse() # Reverse post-order to get forward traversal order
    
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
                current_stroke.extend(path_pts[1:])
    if current_stroke:
        comp_strokes.append(current_stroke)
        
    all_strokes.extend(comp_strokes)

print(f"Total strokes generated with direction-aware Hierholzer: {len(all_strokes)}")
