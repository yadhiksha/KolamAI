import cv2
import numpy as np
import math
from typing import List, Dict, Tuple, Optional
from collections import defaultdict
from services.dot_detector import DotDetector
from services.grid_analyzer import GridAnalyzer
from services.line_tracer import LineTracer

def estimate_true_radius(binary, cx, cy):
    h, w = binary.shape
    cx_i, cy_i = int(round(cx)), int(round(cy))
    if binary[cy_i, cx_i] == 0:
        found_start = False
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                ny, nx = cy_i + dy, cx_i + dx
                if 0 <= nx < w and 0 <= ny < h and binary[ny, nx] == 255:
                    cx_i, cy_i = nx, ny
                    found_start = True
                    break
            if found_start:
                break
        if not found_start:
            return 3.0
            
    dirs = [
        (1, 0), (-1, 0), (0, 1), (0, -1),
        (1, 1), (-1, -1), (1, -1), (-1, 1)
    ]
    dists = []
    for dx, dy in dirs:
        dist = 0
        for step in range(1, 30):
            nx = cx_i + dx * step
            ny = cy_i + dy * step
            if nx < 0 or nx >= w or ny < 0 or ny >= h:
                break
            if binary[ny, nx] == 0:
                break
            dist += 1
        dists.append(dist)
    return np.median(dists)

def test_dynamic_hierholzer(img_path):
    img = cv2.imread(img_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    detection = DotDetector.detect_dots(binary)
    dots = detection["dots"]
    grid_analysis = GridAnalyzer.analyze(dots)
    
    avg_spacing = grid_analysis.get("avg_spacing", 18.68)
    
    # Preprocess
    img_copy = binary.copy()
    close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    img_copy = cv2.morphologyEx(img_copy, cv2.MORPH_CLOSE, close_kernel)
    
    # Erase dots using dynamic radius + 1px padding
    dot_clearance = []
    for dot in dots:
        cx_val = int(round(dot["x"]))
        cy_val = int(round(dot["y"]))
        r_est = estimate_true_radius(binary, cx_val, cy_val)
        erase_r = max(2, int(round(r_est)) + 1)
        cv2.circle(img_copy, (cx_val, cy_val), erase_r, 0, -1)
        dot_clearance.append((dot["x"], dot["y"], erase_r))
        
    # Skeletonize
    skel = np.zeros(img_copy.shape, dtype=np.uint8)
    element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
    img_skel = img_copy.copy()
    while True:
        eroded = cv2.erode(img_skel, element)
        temp = cv2.dilate(eroded, element)
        temp = cv2.subtract(img_skel, temp)
        skel = cv2.bitwise_or(skel, temp)
        img_skel = eroded.copy()
        if cv2.countNonZero(img_skel) == 0:
            break
            
    # Safety net
    for (dcx, dcy, dr) in dot_clearance:
        cv2.circle(skel, (int(round(dcx)), int(round(dcy))), dr, 0, -1)
        
    # Trace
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

    spur_threshold = max(10, int(avg_spacing * 0.5))
    pixels = prune_skeleton(pixels, threshold=spur_threshold)
    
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

    completed_strokes = []
    if raw_paths:
        vertex_cluster_radius = max(15.0, avg_spacing * 0.7)
        endpoint_pts = []
        for p in raw_paths:
            endpoint_pts.append(p[0])
            endpoint_pts.append(p[-1])
        vertex_groups = []
        for pt in endpoint_pts:
            placed = False
            for group in vertex_groups:
                d = math.sqrt((pt[0] - group[0][0]) ** 2 + (pt[1] - group[0][1]) ** 2)
                if d < vertex_cluster_radius:
                    group.append(pt)
                    placed = True
                    break
            if not placed:
                vertex_groups.append([pt])
        vertex_coords = []
        for group in vertex_groups:
            gx = sum(p[0] for p in group) / len(group)
            gy = sum(p[1] for p in group) / len(group)
            vertex_coords.append((gx, gy))

        def nearest_vertex(pt):
            best_idx, best_d = 0, float('inf')
            for idx, vc in enumerate(vertex_coords):
                d = math.sqrt((pt[0] - vc[0]) ** 2 + (pt[1] - vc[1]) ** 2)
                if d < best_d:
                    best_d = d
                    best_idx = idx
            return best_idx

        graph = {}
        for i, frag in enumerate(raw_paths):
            u = nearest_vertex(frag[0])
            v = nearest_vertex(frag[-1])
            graph.setdefault(u, []).append({"to": v, "id": i, "virtual": False, "path": frag})
            graph.setdefault(v, []).append({"to": u, "id": i, "virtual": False, "path": frag[::-1]})

        odd_vertices = [u for u, edges_u in graph.items() if len(edges_u) % 2 == 1]
        virtual_id = len(raw_paths)
        unpaired = list(odd_vertices)
        while len(unpaired) > 1:
            u = unpaired.pop(0)
            best_j, best_d = -1, float('inf')
            for j, v in enumerate(unpaired):
                d = math.sqrt((vertex_coords[u][0] - vertex_coords[v][0]) ** 2 +
                               (vertex_coords[u][1] - vertex_coords[v][1]) ** 2)
                if d < best_d:
                    best_d = d
                    best_j = j
            v = unpaired.pop(best_j)
            graph.setdefault(u, []).append({"to": v, "id": virtual_id, "virtual": True, "path": None})
            graph.setdefault(v, []).append({"to": u, "id": virtual_id, "virtual": True, "path": None})
            virtual_id += 1

        used_edge_ids = set()

        def edge_tangent(edge, u):
            if edge["virtual"] or not edge["path"] or len(edge["path"]) < 2:
                vx = vertex_coords[edge["to"]][0] - vertex_coords[u][0]
                vy = vertex_coords[edge["to"]][1] - vertex_coords[u][1]
            else:
                p0, p1 = edge["path"][0], edge["path"][min(4, len(edge["path"]) - 1)]
                vx, vy = p1[0] - p0[0], p1[1] - p0[1]
            d = math.sqrt(vx * vx + vy * vy)
            return (vx / d, vy / d) if d > 0 else (0.0, 0.0)

        def pick_next_edge(u, incoming_dir):
            options = [e for e in graph.get(u, []) if e["id"] not in used_edge_ids]
            if not options:
                return None
            if incoming_dir is None or len(options) == 1:
                return options[0]
            best_edge, best_score = options[0], -2.0
            for e in options:
                tx, ty = edge_tangent(e, u)
                score = incoming_dir[0] * tx + incoming_dir[1] * ty
                if score > best_score:
                    best_score = score
                    best_edge = e
            return best_edge

        def hierholzer(start_v):
            vertex_stack = [start_v]
            dir_stack = [None]
            edge_stack = [None]
            result_edges = []
            while vertex_stack:
                u = vertex_stack[-1]
                edge = pick_next_edge(u, dir_stack[-1])
                if edge is not None:
                    used_edge_ids.add(edge["id"])
                    tx, ty = edge_tangent(edge, u)
                    vertex_stack.append(edge["to"])
                    dir_stack.append((tx, ty))
                    edge_stack.append(edge)
                else:
                    popped_edge = edge_stack.pop()
                    vertex_stack.pop()
                    dir_stack.pop()
                    if popped_edge is not None:
                        result_edges.append(popped_edge)
            result_edges.reverse()
            return result_edges

        remaining_vertices = list(graph.keys())
        for v in remaining_vertices:
            if any(e["id"] not in used_edge_ids for e in graph.get(v, [])):
                circuit = hierholzer(v)
                if not circuit:
                    continue
                current_stroke = []
                for edge in circuit:
                    if edge["virtual"]:
                        if current_stroke:
                            completed_strokes.append(current_stroke)
                            current_stroke = []
                        continue
                    pts = edge["path"]
                    if not current_stroke:
                        current_stroke = list(pts)
                    else:
                        current_stroke.extend(pts[1:])
                if current_stroke:
                    completed_strokes.append(current_stroke)

    print(f"Hierholzer dynamic strokes count = {len(completed_strokes)}")

test_dynamic_hierholzer("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
