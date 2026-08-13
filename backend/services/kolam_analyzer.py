import math
from typing import List, Dict, Tuple, Optional

class KolamAnalyzer:
    """
    Analyzes the geometric structure and symmetry of a Kolam grid and graph
    using coordinate-space checks.
    
    Terminology & Axis Mappings (per User Request):
    - Vertical Reflection (Reflection across Vertical line x = cx):
      (x, y) -> (2*cx - x, y)  [Left-Right Reflection]
    - Horizontal Reflection (Reflection across Horizontal line y = cy):
      (x, y) -> (x, 2*cy - y)  [Top-Bottom Reflection]
    - Rotational Symmetry (180-deg rotation around (cx, cy)):
      (x, y) -> (2*cx - x, 2*cy - y)  [Point Reflection]
    """

    @staticmethod
    def analyze(dots: List[Dict], edges: List[Dict], grid_analysis: Dict, binary_img = None) -> Dict:
        """
        Runs coordinate-space symmetry checks for dots and graph edges.
        """
        if not dots:
            return {
                "success": False,
                "message": "No dots available for structural analysis."
            }

        # 1. Spacings
        rows_count = grid_analysis.get("rows", 0)
        cols_count = grid_analysis.get("columns", 0)
        avg_spacing = grid_analysis.get("avg_spacing", 18.68)
        if avg_spacing <= 0.0:
            avg_spacing = 18.68

        # 2. Bounding Box
        xs = [d["x"] for d in dots]
        ys = [d["y"] for d in dots]
        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)
        
        bounding_box = {
            "x_min": round(x_min, 2),
            "y_min": round(y_min, 2),
            "x_max": round(x_max, 2),
            "y_max": round(y_max, 2),
            "width": round(x_max - x_min, 2),
            "height": round(y_max - y_min, 2)
        }

        # Calculate spacing statistics
        row_map = {}
        col_map = {}
        for d in dots:
            r, c = d.get("row"), d.get("column")
            if r is not None:
                row_map.setdefault(r, []).append(d)
            if c is not None:
                col_map.setdefault(c, []).append(d)
                
        h_spacings = []
        for r, r_dots in row_map.items():
            sorted_row = sorted(r_dots, key=lambda d: d["x"])
            for d1, d2 in zip(sorted_row[:-1], sorted_row[1:]):
                diff = d2["x"] - d1["x"]
                if diff > 2.0:
                    h_spacings.append(diff)
                    
        v_spacings = []
        for c, c_dots in col_map.items():
            sorted_col = sorted(c_dots, key=lambda d: d["y"])
            for d1, d2 in zip(sorted_col[:-1], sorted_col[1:]):
                diff = d2["y"] - d1["y"]
                if diff > 2.0:
                    v_spacings.append(diff)

        avg_h_spacing = round(sum(h_spacings) / len(h_spacings), 2) if h_spacings else avg_spacing
        avg_v_spacing = round(sum(v_spacings) / len(v_spacings), 2) if v_spacings else avg_spacing
        avg_d_spacing = round(math.sqrt(avg_h_spacing**2 + avg_v_spacing**2), 2)

        # 3. Centers
        # Bounding box center
        cx_bbox = (x_min + x_max) / 2.0
        cy_bbox = (y_min + y_max) / 2.0
        
        # Centroid center
        cx_centroid = sum(xs) / len(dots)
        cy_centroid = sum(ys) / len(dots)
        
        # Grid center (dot closest to bounding box center)
        grid_center_dot = min(dots, key=lambda d: math.sqrt((d["x"] - cx_bbox)**2 + (d["y"] - cy_bbox)**2))
        cx_grid = grid_center_dot["x"]
        cy_grid = grid_center_dot["y"]

        # Primary center for symmetry analysis
        cx, cy = cx_bbox, cy_bbox

        # 4. Symmetry Calculations
        tolerance = 0.30 * avg_spacing  # Match tolerance (30% of spacing)

        # Helper to find nearest dot
        def find_nearest_dot(px: float, py: float) -> Tuple[Optional[Dict], float]:
            best_dist = float("inf")
            best_dot = None
            for d in dots:
                dist = math.sqrt((d["x"] - px)**2 + (d["y"] - py)**2)
                if dist < best_dist:
                    best_dist = dist
                    best_dot = d
            return best_dot, best_dist

        # Map dot key (row, column) to dot for quick neighbor and edge checks
        node_map = {}
        for d in dots:
            node_map[(d["row"], d["column"])] = d

        # Set of canonical edge keys
        edges_set = set()
        for e in edges:
            fr = (e["from"]["row"], e["from"]["column"])
            to = (e["to"]["row"], e["to"]["column"])
            edges_set.add(tuple(sorted([fr, to])))

        # A. DOT-ONLY SYMMETRY
        dot_v_matches = 0
        dot_h_matches = 0
        dot_rot_matches = 0

        for d in dots:
            # Vertical Reflection: (2cx - x, y)
            rx, ry = 2*cx - d["x"], d["y"]
            _, dist = find_nearest_dot(rx, ry)
            if dist <= tolerance:
                dot_v_matches += 1

            # Horizontal Reflection: (x, 2cy - y)
            rx, ry = d["x"], 2*cy - d["y"]
            _, dist = find_nearest_dot(rx, ry)
            if dist <= tolerance:
                dot_h_matches += 1

            # Rotational Symmetry: (2cx - x, 2cy - y)
            rx, ry = 2*cx - d["x"], 2*cy - d["y"]
            _, dist = find_nearest_dot(rx, ry)
            if dist <= tolerance:
                dot_rot_matches += 1

        total_dots = len(dots)
        dot_v_score = round(dot_v_matches / total_dots, 3) if total_dots > 0 else 1.0
        dot_h_score = round(dot_h_matches / total_dots, 3) if total_dots > 0 else 1.0
        dot_rot_score = round(dot_rot_matches / total_dots, 3) if total_dots > 0 else 1.0

        # B. GRAPH (EDGE) SYMMETRY
        graph_v_matches = 0
        graph_h_matches = 0
        graph_rot_matches = 0

        for e in edges:
            # Get endpoint nodes
            n1 = node_map[(e["from"]["row"], e["from"]["column"])]
            n2 = node_map[(e["to"]["row"], e["to"]["column"])]

            # Check Vertical Reflection (left-right)
            r1_v, _ = find_nearest_dot(2*cx - n1["x"], n1["y"])
            r2_v, _ = find_nearest_dot(2*cx - n2["x"], n2["y"])
            if r1_v and r2_v:
                key = tuple(sorted([(r1_v["row"], r1_v["column"]), (r2_v["row"], r2_v["column"])]))
                if key in edges_set:
                    graph_v_matches += 1

            # Check Horizontal Reflection (top-bottom)
            r1_h, _ = find_nearest_dot(n1["x"], 2*cy - n1["y"])
            r2_h, _ = find_nearest_dot(n2["x"], 2*cy - n2["y"])
            if r1_h and r2_h:
                key = tuple(sorted([(r1_h["row"], r1_h["column"]), (r2_h["row"], r2_h["column"])]))
                if key in edges_set:
                    graph_h_matches += 1

            # Check 180 Rotational
            r1_rot, _ = find_nearest_dot(2*cx - n1["x"], 2*cy - n1["y"])
            r2_rot, _ = find_nearest_dot(2*cx - n2["x"], 2*cy - n2["y"])
            if r1_rot and r2_rot:
                key = tuple(sorted([(r1_rot["row"], r1_rot["column"]), (r2_rot["row"], r2_rot["column"])]))
                if key in edges_set:
                    graph_rot_matches += 1

        total_edges = len(edges)
        graph_v_score = round(graph_v_matches / total_edges, 3) if total_edges > 0 else 1.0
        graph_h_score = round(graph_h_matches / total_edges, 3) if total_edges > 0 else 1.0
        graph_rot_score = round(graph_rot_matches / total_edges, 3) if total_edges > 0 else 1.0

        # Overall assessment based on Graph edge symmetry scores
        # We average vertical, horizontal, and rotational scores
        overall_score = round((graph_v_score + graph_h_score + graph_rot_score) / 3.0, 3)
        if overall_score >= 0.95:
            assessment = "highly symmetric"
        elif overall_score >= 0.80:
            assessment = "approximately symmetric"
        elif overall_score >= 0.50:
            assessment = "low-confidence symmetry"
        else:
            assessment = "asymmetric"

        # Determine if symmetry is detected (threshold = 0.85)
        h_detected = graph_h_score >= 0.85
        v_detected = graph_v_score >= 0.85
        rot_detected = graph_rot_score >= 0.85

        return {
            "success": True,
            "grid": {
                "rows": rows_count,
                "columns": cols_count,
                "dot_count": total_dots,
                "average_spacing": avg_spacing
            },
            "symmetry": {
                "horizontal": {
                    "detected": bool(h_detected),
                    "score": graph_h_score
                },
                "vertical": {
                    "detected": bool(v_detected),
                    "score": graph_v_score
                },
                "rotational": {
                    "detected": bool(rot_detected),
                    "score": graph_rot_score
                },
                "overall_score": overall_score,
                "assessment": assessment,
                "dot_symmetry": {
                    "horizontal": dot_h_score,
                    "vertical": dot_v_score,
                    "rotational": dot_rot_score
                },
                "graph_symmetry": {
                    "horizontal": graph_h_score,
                    "vertical": graph_v_score,
                    "rotational": graph_rot_score
                }
            },
            "geometry": {
                "center": {
                    "x": round(cx, 2),
                    "y": round(cy, 2)
                },
                "bounding_box": bounding_box,
                "spacing": {
                    "horizontal": avg_h_spacing,
                    "vertical": avg_v_spacing,
                    "diagonal": avg_d_spacing
                },
                "centers": {
                    "bounding_box": {
                        "x": round(cx_bbox, 2),
                        "y": round(cy_bbox, 2)
                    },
                    "centroid": {
                        "x": round(cx_centroid, 2),
                        "y": round(cy_centroid, 2)
                    },
                    "grid": {
                        "x": round(cx_grid, 2),
                        "y": round(cy_grid, 2)
                    }
                }
            },
            "graph": {
                "nodes": total_dots,
                "edges": total_edges
            },
            "tutorial": KolamAnalyzer.generate_tutorial_steps(dots, edges, binary_img)
        }

    @staticmethod
    def generate_tutorial_steps(dots: List[Dict], edges: List[Dict], binary_img = None) -> List[Dict]:
        """
        Generates continuous drawing paths (strokes) for the tutorial.
        If binary_img is provided, it extracts the actual centerlines of the strokes
        using morphological skeletonization after erasing the dots.
        Otherwise, it falls back to the edge-based path grouping for tests/verification.
        """
        if binary_img is None:
            return KolamAnalyzer._generate_fallback_tutorial_steps(dots, edges)

        try:
            import cv2
            import numpy as np

            avg_spacing = 18.68
            if dots:
                # Estimate average spacing
                xs = sorted(list(set([d["x"] for d in dots])))
                diffs = [x2 - x1 for x1, x2 in zip(xs[:-1], xs[1:]) if x2 - x1 > 2.0]
                if diffs:
                    avg_spacing = sum(diffs) / len(diffs)

            # Define true radius estimation helper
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

            # 1. Erase dots from binary image copy to isolate stroke lines
            img = binary_img.copy()
            if len(img.shape) == 3:
                img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            _, img = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)

            # Apply morphological closing to bridge gaps in the strokes first
            close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            img = cv2.morphologyEx(img, cv2.MORPH_CLOSE, close_kernel)

            # Erase dots using dynamic radius estimation + 1px padding
            dot_clearance = []
            for dot in dots:
                cx_val = int(round(dot["x"]))
                cy_val = int(round(dot["y"]))
                erase_r = max(2, int(round(r_est)) - 1)
                cv2.circle(img, (cx_val, cy_val), erase_r, 0, -1)
                dot_clearance.append((dot["x"], dot["y"], erase_r))

            # 2. Extract morphological skeleton of the remaining strokes
            skel = np.zeros(img.shape, dtype=np.uint8)
            element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
            while True:
                eroded = cv2.erode(img, element)
                temp = cv2.dilate(eroded, element)
                temp = cv2.subtract(img, temp)
                skel = cv2.bitwise_or(skel, temp)
                img = eroded.copy()
                if cv2.countNonZero(img) == 0:
                    break

            # 2b. Safety net: explicitly discard any surviving skeleton pixel that still falls inside a
            # dot's clearance zone. The morphological CLOSE in step 1 runs BEFORE dot erasure, so on rare
            # occasions it can bridge a curve pixel back across the erased disk; this second pass
            # guarantees the DOT LAYER and the KOLAM DRAWING PATH LAYER never share a pixel.
            for (dcx, dcy, dr) in dot_clearance:
                cv2.circle(skel, (int(round(dcx)), int(round(dcy))), int(math.ceil(dr)), 0, -1)

            # 3. Trace skeleton pixel centerlines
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

            # Spur pruning to remove skeleton noise before tracing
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
                            # If we reach a junction pixel, stop tracing the spur
                            if len(neighbors) > 2:
                                break
                            next_p = unvisited[0]
                            path.append(next_p)
                            visited.add(next_p)
                            current = next_p
                            
                        if len(path) < threshold:
                            # Remove spur pixels except the junction connection point
                            for p in path[:-1]:
                                pixels_set.discard(p)
                            spurs_removed = True
                            
                    if not spurs_removed:
                        break
                return pixels_set

            # Prune spurs shorter than 10 pixels
            # Scale the spur threshold to the image's own dot spacing rather than a fixed 10px --
            # on higher-resolution scans a fixed small threshold leaves rasterization noise behind,
            # which shows up as false junctions and fragments an otherwise-continuous curve into
            # more separate raw_paths (and therefore more pen lifts) than the real Kolam needs.
            spur_threshold = max(10, int(avg_spacing * 0.5))
            pixels = prune_skeleton(pixels, threshold=spur_threshold)

            # Compute degree of each pixel in the skeleton
            degrees = {p: len(get_neighbors(p, pixels)) for p in pixels}
            # Standard pixels are visited once, junctions are visited up to twice (for crossings)
            max_visits = {p: 2 if degrees[p] > 2 else 1 for p in pixels}
            visit_count = {p: 0 for p in pixels}

            raw_paths = []

            def get_next_start():
                # 1. endpoints first (degree 1)
                for p in sorted(list(pixels)):
                    if degrees[p] == 1 and visit_count[p] < max_visits[p]:
                        return p
                # 2. standard pixels (degree 2)
                for p in sorted(list(pixels)):
                    if degrees[p] == 2 and visit_count[p] < max_visits[p]:
                        return p
                # 3. junction pixels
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
                    # Filter to candidates that can still be visited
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
                            
                    # Update direction using exponential moving average (EMA)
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
                    
                    # Closed loop check: if we return close to the start pixel, stop!
                    if len(path) > 6:
                        dist_to_start = math.sqrt((current[0] - start[0])**2 + (current[1] - start[1])**2)
                        if dist_to_start < 2.0:
                            break
                            
                if len(path) >= 12:
                    raw_paths.append(path)

            # 4. Reconstruct continuous, human-drawable strokes from the raw skeleton fragments.
            #
            # NOTE ON THE OLD BEHAVIOUR (why it produced unfollowable, dot-crossing tutorials):
            # The previous implementation chained `raw_paths` with a nearest-neighbor "bridge" --
            # whichever fragment endpoint was spatially closest to the current stroke's tip got
            # glued on next, even if the two fragments belonged to completely different loops.
            # That glue was drawn as a straight line between the two endpoints (via the Bezier
            # interpolation in the frontend), so the tutorial would draw part of one loop, invent a
            # straight-line jump across the grid (frequently straight through a dot, since dots sit
            # at the natural "closest point" between adjacent loop fragments), and resume elsewhere.
            # It also optimized purely for proximity, not for which fragment was topologically the
            # real continuation of the curve -- hence "half a loop, jump away, come back later".
            #
            # THE FIX: treat the fragments as edges of a graph. Two fragments are only ever chained
            # together if they truly share a physical skeleton junction (a point where the actual ink
            # meets), never because their endpoints happen to be geometrically nearby. We then walk an
            # Eulerian circuit/trail over that graph (Hierholzer's algorithm), which guarantees every
            # bit of stroke is visited exactly once and the pen only ever continues along real,
            # physically-connected ink -- never a fabricated jump. At junctions with more than one
            # option we bias the choice toward the option that continues straightest ahead, since a
            # person's pen naturally drives straight through a Kolam crossing rather than making a
            # sharp turn onto a different curve.
            completed_strokes = []
            if raw_paths:
                vertex_cluster_radius = max(15.0, avg_spacing * 0.7)

                # 4a. Cluster raw_path endpoints into topological vertices (real junction points only)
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

                # 4b. Build the real adjacency graph -- each raw fragment is ONE physical edge
                graph = {}
                for i, frag in enumerate(raw_paths):
                    u = nearest_vertex(frag[0])
                    v = nearest_vertex(frag[-1])
                    graph.setdefault(u, []).append({"to": v, "id": i, "virtual": False, "path": frag})
                    graph.setdefault(v, []).append({"to": u, "id": i, "virtual": False, "path": frag[::-1]})

                # Determine if the Kolam is genuinely one-stroke drawable before adding virtual edges
                visited_nodes = set()
                real_components = []
                active_vertices = [u for u in graph if any(not e["virtual"] for e in graph[u])]
                for start_node in active_vertices:
                    if start_node in visited_nodes:
                        continue
                    comp = []
                    queue = [start_node]
                    visited_nodes.add(start_node)
                    while queue:
                        curr = queue.pop(0)
                        comp.append(curr)
                        for edge in graph.get(curr, []):
                            if not edge["virtual"]:
                                neigh = edge["to"]
                                if neigh not in visited_nodes:
                                    visited_nodes.add(neigh)
                                    queue.append(neigh)
                    real_components.append(comp)

                num_real_components = len(real_components)
                odd_vertices = [u for u in graph if sum(1 for e in graph[u] if not e["virtual"]) % 2 == 1]
                num_odd_degree = len(odd_vertices)

                is_one_stroke = (num_real_components == 1 and num_odd_degree in (0, 2))

                if is_one_stroke:
                    # ==================================================
                    # ONE-STROKE MODE (YES BRANCH)
                    # ==================================================
                    print(f"ONE-STROKE DRAWABLE DETECTED: components={num_real_components}, odd_degrees={num_odd_degree}")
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
                        options = [e for e in graph.get(u, []) if e["id"] not in used_edge_ids and not e["virtual"]]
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

                    # Start at one of the odd-degree vertices if present (Eulerian trail),
                    # otherwise start at the first active vertex (Eulerian circuit)
                    start_v = odd_vertices[0] if num_odd_degree == 2 else active_vertices[0]
                    circuit = hierholzer(start_v)

                    current_stroke = []
                    for edge in circuit:
                        pts = edge["path"]
                        if not current_stroke:
                            current_stroke = list(pts)
                        else:
                            current_stroke.extend(pts[1:])
                    if current_stroke:
                        completed_strokes.append(current_stroke)
                else:
                    # ==================================================
                    # EXISTING MODE (NO BRANCH)
                    # ==================================================
                    # 4c. Odd-degree vertices need a pen lift to make the trail Eulerian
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

                    # 4d. Hierholzer's algorithm with a "go straightest" tie-breaker at junctions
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

                # Any fragment that never made it into the graph (degenerate 1-pixel case) is
                # dropped rather than force-glued -- silently losing a sliver is far less harmful
                # than inventing a fake straight-line stroke across the design.

            # 5. Format paths for frontend with downsampling & spacing matching
            # Map dot locations to their dynamic clear radius for quick lookup
            dot_radii = {}
            for dot in dots:
                cx_val = int(round(dot["x"]))
                cy_val = int(round(dot["y"]))
                r_est = estimate_true_radius(binary_img, cx_val, cy_val)
                dot_radii[(cx_val, cy_val)] = max(2, int(round(r_est)) + 1)

            def clear_of_all_dots(pt):
                # Belt-and-braces: even though dot pixels were already excluded from the skeleton
                # (steps 1 and 2b), re-check here so the DOT LAYER and KOLAM DRAWING PATH LAYER are
                # guaranteed to never overlap in the data actually sent to the frontend.
                for (cx, cy), erase_r in dot_radii.items():
                    if math.sqrt((pt[0] - cx) ** 2 + (pt[1] - cy) ** 2) < erase_r:
                        return False
                return True

            strokes = []
            stroke_number = 1
            for rpath in completed_strokes:
                rpath = [pt for pt in rpath if clear_of_all_dots(pt)]
                if len(rpath) < 2:
                    continue

                # ==================================================
                # LOCAL HOOK/LOOP RECONSTRUCTION FROM ORIGINAL IMAGE
                # ==================================================
                h_img, w_img = binary_img.shape
                n_pts = len(rpath)
                
                # 1. Associate each path point with its single closest dot within a reasonable threshold
                dot_assoc = [None] * n_pts
                for idx, pt in enumerate(rpath):
                    best_dot = None
                    best_d = float('inf')
                    for dot in dots:
                        d = math.sqrt((pt[0] - dot["x"])**2 + (pt[1] - dot["y"])**2)
                        if d < best_d:
                            best_d = d
                            best_dot = dot
                    if best_d < avg_spacing * 1.25:
                        dot_assoc[idx] = best_dot

                # 2. Identify hooks per dot
                is_hook = [False] * n_pts
                hook_dots = [None] * n_pts
                
                for dot in dots:
                    dcx, dcy = dot["x"], dot["y"]
                    r_val = dot.get("radius", 6.0) or 6.0
                    
                    # Find all indices associated with this dot
                    near_indices = [idx for idx, d in enumerate(dot_assoc) if d == dot]
                    if not near_indices:
                        continue
                        
                    # Group into contiguous index ranges
                    ranges = []
                    start_r = near_indices[0]
                    prev_r = near_indices[0]
                    for idx in near_indices[1:]:
                        if idx == prev_r + 1:
                            prev_r = idx
                        else:
                            ranges.append((start_r, prev_r))
                            start_r = idx
                            prev_r = idx
                    ranges.append((start_r, prev_r))
                    
                    for r_start, r_end in ranges:
                        if r_end - r_start < 2:
                            continue
                            
                        # Calculate angular sweep around dot center to confirm it's a hook
                        angles = []
                        for idx in range(r_start, r_end + 1):
                            pt = rpath[idx]
                            ang = math.atan2(pt[1] - dcy, pt[0] - dcx)
                            angles.append(ang)
                        unwrapped = np.unwrap(angles)
                        sweep = float(np.max(unwrapped) - np.min(unwrapped))
                        
                        if sweep > 0.8:
                            for idx in range(r_start, r_end + 1):
                                is_hook[idx] = True
                                hook_dots[idx] = dot

                # 3. Reconstruct each hook segment around its associated dot
                reconstructed_rpath = []
                idx = 0
                while idx < n_pts:
                    if not is_hook[idx]:
                        reconstructed_rpath.append(rpath[idx])
                        idx += 1
                    else:
                        h_start = idx
                        associated_dot = hook_dots[h_start]
                        while idx < n_pts and is_hook[idx] and hook_dots[idx] == associated_dot:
                            idx += 1
                        h_end = idx - 1
                        
                        dcx = associated_dot["x"]
                        dcy = associated_dot["y"]
                        dot_r = associated_dot.get("radius", 6.0) or 6.0
                        
                        # Calculate start and end angles
                        pt_start = rpath[h_start]
                        pt_end = rpath[h_end]
                        ang_start = math.atan2(pt_start[1] - dcy, pt_start[0] - dcx)
                        ang_end = math.atan2(pt_end[1] - dcy, pt_end[0] - dcx)
                        
                        # Unwrap angles to step smoothly
                        diff = ang_end - ang_start
                        while diff > math.pi:
                            ang_end -= 2 * math.pi
                            diff = ang_end - ang_start
                        while diff < -math.pi:
                            ang_end += 2 * math.pi
                            diff = ang_end - ang_start
                            
                        num_steps = max(15, (h_end - h_start) * 2)
                        angles = np.linspace(ang_start, ang_end, num_steps)
                        
                        # Cast rays to find midpoints of the original binary mask
                        radii = []
                        valid_steps = []
                        for step_idx, theta in enumerate(angles):
                            cos_t = math.cos(theta)
                            sin_t = math.sin(theta)
                            
                            white_segments = []
                            current_segment = []
                            
                            # Start outside the dot to avoid sampling the dot itself
                            start_dist = int(dot_r * 1.3)
                            end_dist = int(avg_spacing * 1.3)
                            
                            for r in range(start_dist, end_dist):
                                rx = dcx + r * cos_t
                                ry = dcy + r * sin_t
                                ix, iy = int(round(rx)), int(round(ry))
                                if 0 <= ix < w_img and 0 <= iy < h_img:
                                    if binary_img[iy, ix] == 255:
                                        current_segment.append(r)
                                    else:
                                        if current_segment:
                                            white_segments.append(current_segment)
                                            current_segment = []
                                else:
                                    break
                            if current_segment:
                                white_segments.append(current_segment)
                                
                            if white_segments:
                                # Use the first white segment (which is the curve)
                                loop_segment = white_segments[0]
                                mid_r = float(sum(loop_segment)) / len(loop_segment)
                                radii.append(mid_r)
                                valid_steps.append(step_idx)
                            else:
                                radii.append(None)
                                
                        rec_pts = []
                        if len(valid_steps) >= 3:
                            # Fill in any None values using linear interpolation
                            for step_idx in range(num_steps):
                                if radii[step_idx] is None:
                                    before_idx = max([v for v in valid_steps if v < step_idx], default=valid_steps[0])
                                    after_idx = min([v for v in valid_steps if v > step_idx], default=valid_steps[-1])
                                    r_before = radii[before_idx]
                                    r_after = radii[after_idx]
                                    if before_idx == after_idx:
                                        radii[step_idx] = r_before
                                    else:
                                        t = (step_idx - before_idx) / (after_idx - before_idx)
                                        radii[step_idx] = r_before + t * (r_after - r_before)
                                        
                            # Smooth the radii sequence using moving average (window size 5)
                            smoothed_radii = []
                            for step_idx in range(num_steps):
                                window_vals = []
                                for offset in [-2, -1, 0, 1, 2]:
                                    w_idx = min(max(0, step_idx + offset), num_steps - 1)
                                    window_vals.append(radii[w_idx])
                                smoothed_radii.append(sum(window_vals) / 5.0)
                                
                            # Convert back to Cartesian coordinates
                            for step_idx in range(num_steps):
                                r_val = smoothed_radii[step_idx]
                                theta = angles[step_idx]
                                rx = dcx + r_val * math.cos(theta)
                                ry = dcy + r_val * math.sin(theta)
                                rec_pts.append((rx, ry))
                                
                        if len(rec_pts) >= 5:
                            # Apply safety clearance constraint
                            safety_margin = 3.5
                            min_clearance = dot_r + safety_margin
                            
                            safe_rec_pts = []
                            for rx, ry in rec_pts:
                                dist = math.sqrt((rx - dcx)**2 + (ry - dcy)**2)
                                if dist < min_clearance:
                                    if dist > 0.1:
                                        rx = dcx + (rx - dcx) / dist * min_clearance
                                        ry = dcy + (ry - dcy) / dist * min_clearance
                                    else:
                                        rx = dcx + min_clearance
                                        ry = dcy
                                safe_rec_pts.append((rx, ry))
                                
                            # Smooth blend at boundaries (Hermite/Linear) to preserve entry/exit positions and tangents
                            blend_len = min(4, len(safe_rec_pts) // 2)
                            for j in range(blend_len):
                                t_start = j / float(blend_len - 1) if blend_len > 1 else 1.0
                                orig_start = rpath[min(h_start + j, h_end)]
                                safe_rec_pts[j] = (
                                    (1.0 - t_start) * orig_start[0] + t_start * safe_rec_pts[j][0],
                                    (1.0 - t_start) * orig_start[1] + t_start * safe_rec_pts[j][1]
                                )
                                t_end = j / float(blend_len - 1) if blend_len > 1 else 1.0
                                k = len(safe_rec_pts) - 1 - j
                                orig_end = rpath[max(h_end - j, h_start)]
                                safe_rec_pts[k] = (
                                    (1.0 - t_end) * orig_end[0] + t_end * safe_rec_pts[k][0],
                                    (1.0 - t_end) * orig_end[1] + t_end * safe_rec_pts[k][1]
                                )
                            reconstructed_rpath.extend(safe_rec_pts)
                        else:
                            # Fallback if ray-casting failed to find the loop
                            reconstructed_rpath.extend(rpath[h_start : h_end + 1])
                rpath = reconstructed_rpath

                # 1. Remove duplicate/consecutive identical points
                unique_pts = []
                for pt in rpath:
                    pt_xy = (float(pt[0]), float(pt[1]))
                    if not unique_pts or unique_pts[-1] != pt_xy:
                        unique_pts.append(pt_xy)
                if len(unique_pts) < 2:
                    continue

                # 2. Local moving average to reduce tiny jitter
                jitter_free = []
                n_pts = len(unique_pts)
                for i in range(n_pts):
                    if i == 0 or i == n_pts - 1:
                        jitter_free.append(unique_pts[i])
                    else:
                        p_prev = unique_pts[i-1]
                        p_curr = unique_pts[i]
                        p_next = unique_pts[i+1]
                        mx = (p_prev[0] + p_curr[0] + p_next[0]) / 3.0
                        my = (p_prev[1] + p_curr[1] + p_next[1]) / 3.0
                        jitter_free.append((mx, my))

                # 3. Calculate cumulative arc length
                dists = [0.0]
                for j in range(1, len(jitter_free)):
                    dx = jitter_free[j][0] - jitter_free[j-1][0]
                    dy = jitter_free[j][1] - jitter_free[j-1][1]
                    dists.append(dists[-1] + math.sqrt(dx*dx + dy*dy))

                total_length = dists[-1]
                if total_length < 2.0:
                    continue

                # Resample at uniform arc-length spacing
                step_size = max(3.0, avg_spacing * 0.2)
                num_samples = max(4, int(round(total_length / step_size)))
                resampled_pts = []
                for k in range(num_samples + 1):
                    target_d = (k / num_samples) * total_length
                    idx = 0
                    while idx < len(dists) - 1 and dists[idx+1] < target_d:
                        idx += 1
                    d0 = dists[idx]
                    d1 = dists[idx+1]
                    p0 = jitter_free[idx]
                    p1 = jitter_free[idx+1]
                    if d1 - d0 < 1e-6:
                        t = 0.0
                    else:
                        t = (target_d - d0) / (d1 - d0)
                    rx = p0[0] + t * (p1[0] - p0[0])
                    ry = p0[1] + t * (p1[1] - p0[1])
                    resampled_pts.append((rx, ry))

                # 4. Local curvature-aware smoothing via normalized Gaussian kernel (window size 5)
                smoothed_pts = []
                n_res = len(resampled_pts)
                weights = [0.06, 0.25, 0.38, 0.25, 0.06] # normalized weights for window size 5
                for i in range(n_res):
                    if i < 2 or i >= n_res - 2:
                        smoothed_pts.append(resampled_pts[i])
                    else:
                        sx, sy = 0.0, 0.0
                        for w_idx, offset in enumerate([-2, -1, 0, 1, 2]):
                            px, py = resampled_pts[i + offset]
                            sx += px * weights[w_idx]
                            sy += py * weights[w_idx]
                        smoothed_pts.append((sx, sy))

                # 5. Project/validate smoothed points against original Kolam curve (binary mask)
                # to guarantee they stay exactly on the ink and never shortcut
                h, w = binary_img.shape
                final_pts = []
                for sx, sy in smoothed_pts:
                    ix = int(round(sx))
                    iy = int(round(sy))
                    
                    # If it's inside the white stroke mask, it's already perfectly on the ink.
                    # We do not project it, preserving the maximum possible curve smoothness.
                    if 0 <= ix < w and 0 <= iy < h and binary_img[iy, ix] == 255:
                        final_pts.append((sx, sy))
                    else:
                        # If it drifted outside the white ink mask, project it back to the nearest centerline skeleton point
                        best_p = min(pixels, key=lambda p: (p[0] - sx)**2 + (p[1] - sy)**2)
                        # We project it directly to the skeleton point to pull it back onto the centerline
                        final_pts.append((float(best_p[0]), float(best_p[1])))

                # 6. Apply Dot Safety Constraint (slide along boundary if entering dot footprint)
                safe_final_pts = []
                for px, py in final_pts:
                    safe_pt = (px, py)
                    for (cx, cy), erase_r in dot_radii.items():
                        dist_to_dot = math.sqrt((px - cx)**2 + (py - cy)**2)
                        if dist_to_dot < erase_r:
                            dx = px - cx
                            dy = py - cy
                            len_d = math.sqrt(dx*dx + dy*dy)
                            if len_d > 0.1:
                                px = cx + (dx / len_d) * erase_r
                                py = cy + (dy / len_d) * erase_r
                            else:
                                px = cx + erase_r
                                py = cy
                            safe_pt = (px, py)
                    safe_final_pts.append(safe_pt)

                # Format smoothed coordinates for output
                downsampled = [{"x": float(pt[0]), "y": float(pt[1])} for pt in safe_final_pts]

                # Find which dots are near this path (highlighted nodes)
                highlighted_nodes = []
                for dot in dots:
                    # Check distance to any point in the original path
                    dists = [math.sqrt((pt[0] - dot["x"])**2 + (pt[1] - dot["y"])**2) for pt in rpath]
                    if dists and min(dists) < avg_spacing * 0.9:
                        highlighted_nodes.append({
                            "row": int(dot["row"]),
                            "column": int(dot["column"])
                        })

                instruction = f"Draw Stroke {stroke_number}: Continuous curve wrapping around adjacent guide dots."
                strokes.append({
                    "step_number": stroke_number,
                    "instruction": instruction,
                    "path_points": downsampled,
                    "highlighted_edges": [], # Not using raw edges for visualization
                    "highlighted_nodes": highlighted_nodes
                })
                stroke_number += 1

            if strokes:
                return strokes

        except Exception as e:
            print(f"Error in skeleton path tracing: {str(e)}")

        # Fallback if anything goes wrong or skeleton is empty
        return KolamAnalyzer._generate_fallback_tutorial_steps(dots, edges)

    @staticmethod
    def _generate_fallback_tutorial_steps(dots: List[Dict], edges: List[Dict]) -> List[Dict]:
        """
        Fallback path grouping when binary_img is unavailable.
        """
        if not edges or not dots:
            return []

        dot_map = {(d["row"], d["column"]): d for d in dots}
        unique_edges = []
        seen_dedup = set()
        for edge in edges:
            if edge["from"]["row"] == edge["to"]["row"] and edge["from"]["column"] == edge["to"]["column"]:
                continue
            ekey = tuple(sorted([
                (edge["from"]["row"], edge["from"]["column"]),
                (edge["to"]["row"], edge["to"]["column"])
            ]))
            if ekey not in seen_dedup:
                seen_dedup.add(ekey)
                unique_edges.append(edge)

        adj = {}
        for edge in unique_edges:
            u = (edge["from"]["row"], edge["from"]["column"])
            v = (edge["to"]["row"], edge["to"]["column"])
            if u not in adj:
                adj[u] = []
            if v not in adj:
                adj[v] = []
            adj[u].append((v, edge))
            adj[v].append((u, edge))

        visited_edges = set()
        strokes = []

        def edge_key(e):
            return tuple(sorted([
                (e["from"]["row"], e["from"]["column"]),
                (e["to"]["row"], e["to"]["column"])
            ]))

        degrees = {node: len(neighbors) for node, neighbors in adj.items()}
        endpoints = [node for node, deg in degrees.items() if deg % 2 != 0]
        if not endpoints:
            endpoints = sorted(list(adj.keys()), key=lambda n: degrees[n], reverse=True)
        else:
            endpoints = sorted(endpoints)

        def get_next_start():
            for ep in endpoints:
                if ep in adj:
                    for _, edge in adj[ep]:
                        if edge_key(edge) not in visited_edges:
                            return ep
            for node in sorted(list(adj.keys())):
                if node in adj:
                    for _, edge in adj[node]:
                        if edge_key(edge) not in visited_edges:
                            return node
            return None

        stroke_number = 1
        while True:
            start_node = get_next_start()
            if start_node is None:
                break

            current_node = start_node
            current_stroke = [current_node]
            prev_vector = None
            stroke_edges = []

            while True:
                candidates = []
                if current_node in adj:
                    for neighbor, edge in adj[current_node]:
                        ekey = edge_key(edge)
                        if ekey not in visited_edges:
                            candidates.append((neighbor, edge, ekey))

                if not candidates:
                    break

                selected = None
                if len(candidates) == 1 or prev_vector is None:
                    selected = candidates[0]
                else:
                    max_dot = -2.0
                    curr_dot_info = dot_map[current_node]
                    px, py = curr_dot_info["x"], curr_dot_info["y"]
                    ix, iy = prev_vector

                    for cand in candidates:
                        neighbor, _, _ = cand
                        neigh_dot = dot_map[neighbor]
                        dx = neigh_dot["x"] - px
                        dy = neigh_dot["y"] - py
                        length = math.sqrt(dx*dx + dy*dy)
                        if length < 1e-3:
                            dot_val = -1.0
                        else:
                            ux = dx / length
                            uy = dy / length
                            dot_val = ix * ux + iy * uy
                        if dot_val > max_dot:
                            max_dot = dot_val
                            selected = cand

                if selected is None:
                    break

                neighbor, edge, ekey = selected
                visited_edges.add(ekey)
                current_stroke.append(neighbor)
                stroke_edges.append(edge)

                curr_dot_info = dot_map[current_node]
                neigh_dot = dot_map[neighbor]
                dx = neigh_dot["x"] - curr_dot_info["x"]
                dy = neigh_dot["y"] - curr_dot_info["y"]
                length = math.sqrt(dx*dx + dy*dy)
                if length > 1e-3:
                    prev_vector = (dx / length, dy / length)
                else:
                    prev_vector = None

                if neighbor in current_stroke[:-1]:
                    break

                current_node = neighbor

            path_points = []
            for node in current_stroke:
                dot_info = dot_map[node]
                path_points.append({
                    "x": dot_info["x"],
                    "y": dot_info["y"],
                    "row": dot_info["row"],
                    "column": dot_info["column"]
                })

            instruction = f"Draw Stroke {stroke_number}: Continuous curve tracing through {len(path_points)} dots."
            strokes.append({
                "step_number": stroke_number,
                "instruction": instruction,
                "path_points": path_points,
                "highlighted_edges": stroke_edges,
                "highlighted_nodes": [
                    {"row": node[0], "column": node[1]} for node in current_stroke
                ]
            })
            stroke_number += 1

        return strokes
