import cv2
import numpy as np
import math
from typing import List, Dict, Tuple, Optional
from collections import defaultdict

class KolamStrokeGenerator:
    """
    Service responsible for inferring and generating smooth, human-drawable
    curved stroke geometry from preprocessed images and grid features.
    Refines paths using image intensity and topological connectivity.
    """

    @staticmethod
    def generate_strokes(
        dots: List[Dict],
        edges: List[Dict],
        binary_img: np.ndarray,
        original_img: Optional[np.ndarray] = None,
        geometry: Optional[Dict] = None,
        symmetry: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Generates continuous drawing paths (strokes) by tracing the morphological skeleton
        of the binary image, refining the points using image intensity, and chaining them.
        """
        if binary_img is None:
            return []

        try:
            avg_spacing = 18.68
            if dots:
                xs = sorted(list(set([d["x"] for d in dots])))
                diffs = [x2 - x1 for x1, x2 in zip(xs[:-1], xs[1:]) if x2 - x1 > 2.0]
                if diffs:
                    avg_spacing = sum(diffs) / len(diffs)

            # Define true radius estimation helper
            def estimate_true_radius(binary, cx, cy):
                h, w = binary.shape
                cx_i, cy_i = int(round(cx)), int(round(cy))
                # Search neighborhood if the exact center pixel is 0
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

            # 1. Preprocess binary image copy
            img = binary_img.copy()
            if len(img.shape) == 3:
                img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            _, img = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)
 
            # Apply 3x3 morphological closing to bridge small gaps without merging adjacent strokes
            close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
            img = cv2.morphologyEx(img, cv2.MORPH_CLOSE, close_kernel)
 
            # Create a clean DOT MASK and subtract it from the curve mask before skeletonization
            refinement_ref = img.copy()
            for dot in dots:
                cx_val = int(round(dot["x"]))
                cy_val = int(round(dot["y"]))
                r_est = estimate_true_radius(img, cx_val, cy_val)
                # Apply a safe 1px padding to guarantee complete erasure of dot borders
                erase_r = max(2, int(round(r_est)) + 1)
                cv2.circle(img, (cx_val, cy_val), erase_r, 0, -1)
                cv2.circle(refinement_ref, (cx_val, cy_val), erase_r, 0, -1)
 
            # 2. Extract morphological skeleton ONLY on the curve mask (dots completely removed)
            skel = np.zeros(img.shape, dtype=np.uint8)
            img_skel_copy = img.copy()
            element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
            while True:
                eroded = cv2.erode(img_skel_copy, element)
                temp = cv2.dilate(eroded, element)
                temp = cv2.subtract(img_skel_copy, temp)
                skel = cv2.bitwise_or(skel, temp)
                img_skel_copy = eroded.copy()
                if cv2.countNonZero(img_skel_copy) == 0:
                    break

            # 3. Find connected components in the skeleton
            num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(skel)

            completed_strokes = []

            for label in range(1, num_labels):
                area = stats[label, cv2.CC_STAT_AREA]
                if area < 120:
                    continue  # Skip small noise, dot rings, and dot residuals
                
                # Get the set of pixels in this component
                comp_pixels = set((x, y) for y, x in np.argwhere(labels == label))
                
                def get_neighbors(p, p_set):
                    px, py = p
                    candidates = [
                        (px - 1, py - 1), (px, py - 1), (px + 1, py - 1),
                        (px - 1, py),                   (px + 1, py),
                        (px - 1, py + 1), (px, py + 1), (px + 1, py + 1)
                    ]
                    return [c for c in candidates if c in p_set]

                # Spur pruning to remove skeleton noise before tracing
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

                # Scale-aware spur pruning threshold based on average dot spacing
                prune_threshold = max(5, int(round(avg_spacing * 0.5)))
                pixels = prune_skeleton(comp_pixels, prune_threshold)
                if not pixels:
                    continue
                    
                degrees = {p: len(get_neighbors(p, pixels)) for p in pixels}
                max_visits = {p: 2 if degrees[p] > 2 else 1 for p in pixels}
                visit_count = {p: 0 for p in pixels}

                raw_paths = []

                def get_next_start():
                    # Endpoints first (degree 1)
                    for p in sorted(list(pixels)):
                        if degrees[p] == 1 and visit_count[p] < max_visits[p]:
                            return p
                    # Standard pixels (degree 2)
                    for p in sorted(list(pixels)):
                        if degrees[p] == 2 and visit_count[p] < max_visits[p]:
                            return p
                    # Junction pixels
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

                # 4. Chain paths of this component using Eulerian circuit / trail cover partitioning
                if not raw_paths:
                    continue
                    
                # Cluster start/end points of the raw paths to form topological vertices
                pts = []
                for p in raw_paths:
                    pts.append(p[0])
                    pts.append(p[-1])
                    
                vertices_list = []
                for pt in pts:
                    found = False
                    for v in vertices_list:
                        # Check distance to the first point of the cluster
                        d = math.sqrt((pt[0] - v[0][0])**2 + (pt[1] - v[0][1])**2)
                        if d < max(15.0, avg_spacing * 0.7):
                            v.append(pt)
                            found = True
                            break
                    if not found:
                        vertices_list.append([pt])
                        
                # Compute vertex centroids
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

                # Build topological adjacency list
                # G[u] = list of edges (to_vertex, edge_id, is_virtual, path_points)
                G = defaultdict(list)
                edge_count = len(raw_paths)
                for i, path in enumerate(raw_paths):
                    u = get_vertex_id(path[0])
                    v = get_vertex_id(path[-1])
                    G[u].append({"to": v, "id": i, "is_virtual": False, "path": path})
                    G[v].append({"to": u, "id": i, "is_virtual": False, "path": path[::-1]})
                    
                # Find odd-degree vertices
                odd_vertices = [u for u in G if len(G[u]) % 2 == 1]
                
                # Pair up odd-degree vertices geometrically using proximity matching to minimize virtual edge lengths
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
                    
                # Hierholzer's algorithm to find an Eulerian circuit with direction-awareness and backtracking (post-order)
                used_edges = set()
                
                def get_best_unused_edge(u, incoming_dir):
                    candidates = []
                    for edge in G[u]:
                        if edge["id"] in used_edges:
                            continue
                        if edge["is_virtual"]:
                            # Virtual edges (representing pen lifts) have lowest priority
                            candidates.append((-2.0, edge))
                        else:
                            if incoming_dir is None:
                                candidates.append((0.0, edge))
                            else:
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
                    candidates.sort(key=lambda x: x[0], reverse=True)
                    return candidates[0][1]

                start_v = list(G.keys())[0] if G else 0
                curr_path = [start_v]
                curr_edges = []
                dir_stack = [None]
                circuit = []
                
                while curr_path:
                    u = curr_path[-1]
                    inc_dir = dir_stack[-1]
                    edge = get_best_unused_edge(u, inc_dir)
                    if edge:
                        used_edges.add(edge["id"])
                        curr_path.append(edge["to"])
                        curr_edges.append(edge)
                        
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
                            
                circuit.reverse() # Reverse post-order to get forward drawing traversal order
                        
                # Split the circuit at virtual edges to get the minimum set of continuous paths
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
                            # Merge consecutive segments continuously
                            d1 = math.sqrt((current_stroke[-1][0] - path_pts[0][0])**2 + (current_stroke[-1][1] - path_pts[0][1])**2)
                            d2 = math.sqrt((current_stroke[-1][0] - path_pts[-1][0])**2 + (current_stroke[-1][1] - path_pts[-1][1])**2)
                            if d2 < d1:
                                current_stroke.extend(path_pts[::-1][1:])
                            else:
                                current_stroke.extend(path_pts[1:])
                if current_stroke:
                    comp_strokes.append(current_stroke)
                    
                completed_strokes.extend(comp_strokes)

            # 5. Refine stroke paths using local centroid attraction (active contours / snake)
            refined_strokes = []
            for stroke in completed_strokes:
                refined_stroke = []
                for pt in stroke:
                    x, y = pt
                    # Look at a local 5x5 window
                    x_min = max(0, int(round(x)) - 2)
                    x_max = min(refinement_ref.shape[1] - 1, int(round(x)) + 2)
                    y_min = max(0, int(round(y)) - 2)
                    y_max = min(refinement_ref.shape[0] - 1, int(round(y)) + 2)
                    
                    window = refinement_ref[y_min:y_max+1, x_min:x_max+1]
                    y_indices, x_indices = np.where(window > 0)
                    
                    if len(x_indices) > 0:
                        cx = x_min + np.mean(x_indices)
                        cy = y_min + np.mean(y_indices)
                        # Blend 80% centroid and 20% original to align closely with stroke pixels
                        rx = 0.2 * x + 0.8 * cx
                        ry = 0.2 * y + 0.8 * cy
                        refined_stroke.append((rx, ry))
                    else:
                        refined_stroke.append((x, y))
                refined_strokes.append(refined_stroke)

            # 6. Format paths for frontend
            strokes = []
            stroke_number = 1
            for rpath in refined_strokes:
                downsampled = []
                for idx, pt in enumerate(rpath):
                    if idx % 3 == 0 or idx == len(rpath) - 1:
                        downsampled.append({"x": float(pt[0]), "y": float(pt[1])})

                highlighted_nodes = []
                for dot in dots:
                    dists = [math.sqrt((pt[0] - dot["x"])**2 + (pt[1] - dot["y"])**2) for pt in rpath]
                    if dists and min(dists) < avg_spacing * 0.9:
                        highlighted_nodes.append({
                            "row": int(dot.get("row", 0)),
                            "column": int(dot.get("column", 0))
                        })

                instruction = f"Draw Stroke {stroke_number}: Continuous curve wrapping around adjacent guide dots."
                strokes.append({
                    "step_number": stroke_number,
                    "instruction": instruction,
                    "path_points": downsampled,
                    "highlighted_edges": [],
                    "highlighted_nodes": highlighted_nodes
                })
                stroke_number += 1

            return strokes

        except Exception as e:
            print(f"Error in KolamStrokeGenerator: {str(e)}")
            return []
