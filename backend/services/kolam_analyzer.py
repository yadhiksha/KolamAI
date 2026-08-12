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
            from services.kolam_stroke_generator import KolamStrokeGenerator
            strokes = KolamStrokeGenerator.generate_strokes(
                dots=dots,
                edges=edges,
                binary_img=binary_img
            )
            if strokes:
                return strokes
        except Exception as e:
            print(f"Error calling KolamStrokeGenerator: {str(e)}")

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
