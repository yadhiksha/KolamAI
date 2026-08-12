import cv2
import numpy as np
import math
from typing import List, Dict, Tuple

class LineTracer:
    """
    Traces actual line/stroke connections between detected Kolam dots (pulli)
    using the preprocessed binary stroke image as evidence.
    """

    @staticmethod
    def _distance(x1: float, y1: float, x2: float, y2: float) -> float:
        """Calculate Euclidean distance between two points."""
        return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

    @staticmethod
    def trace_connections(binary_image: np.ndarray, dots: List[Dict], grid_analysis: Dict) -> Dict:
        """
        Traces connections (horizontal, vertical, diagonal) between adjacent grid dots.
        
        A connection is established only if there is sufficient stroke evidence
        (white pixels) along the path between the dots in the binary image.
        """
        if binary_image is None:
            raise ValueError("Binary image is empty.")
        if not dots:
            return {
                "success": True,
                "node_count": 0,
                "edge_count": 0,
                "nodes": [],
                "edges": [],
                "metadata": {
                    "total_nodes": 0,
                    "total_edges": 0,
                    "horizontal_edges": 0,
                    "vertical_edges": 0,
                    "diagonal_edges": 0,
                    "avg_confidence": 0.0
                }
            }

        # 1. Create a coordinate-indexed map of the grid nodes for fast lookup
        grid = grid_analysis.get("grid", [])
        grid_map = {}
        for row_idx, row in enumerate(grid):
            for col_idx, dot in enumerate(row):
                r = dot.get("row")
                c = dot.get("column")
                if r is not None and c is not None:
                    grid_map[(r, c)] = dot

        # Assemble clean nodes list
        nodes = []
        for key, dot in grid_map.items():
            nodes.append({
                "row": int(key[0]),
                "column": int(key[1]),
                "x": float(dot["x"]),
                "y": float(dot["y"])
            })

        # 2. Form candidate connections in coordinate space
        # We check all pairs within 1.6 * avg_spacing to allow horizontal, vertical,
        # and standard diagonal (1.41 * spacing) connections, but reject long diagonals.
        candidates = []
        avg_spacing = grid_analysis.get("avg_spacing", 18.68)
        if not avg_spacing or avg_spacing <= 0.0:
            avg_spacing = 18.68
        max_dist = avg_spacing * 1.6
        dots_list = list(grid_map.values())
        
        for i, dot_a in enumerate(dots_list):
            ax, ay = float(dot_a["x"]), float(dot_a["y"])
            for j in range(i + 1, len(dots_list)):
                dot_b = dots_list[j]
                bx, by = float(dot_b["x"]), float(dot_b["y"])
                
                dx = bx - ax
                dy = by - ay
                dist = math.sqrt(dx*dx + dy*dy)
                
                if dist <= max_dist:
                    # Enforce canonical ordering (top-to-bottom, left-to-right)
                    if dy > 0.5 or (abs(dy) <= 0.5 and dx > 0.0):
                        first, second = dot_a, dot_b
                        tdx, tdy = dx, dy
                    else:
                        first, second = dot_b, dot_a
                        tdx, tdy = -dx, -dy
                        
                    # Check if there is an intermediate node C on the segment between first and second
                    has_intermediate = False
                    for dot_c in dots_list:
                        if dot_c == first or dot_c == second:
                            continue
                        cx_val, cy_val = float(dot_c["x"]), float(dot_c["y"])
                        ux, uy = tdx, tdy
                        vx, vy = cx_val - float(first["x"]), cy_val - float(first["y"])
                        
                        len_sq = ux*ux + uy*uy
                        if len_sq == 0:
                            continue
                        t = (vx*ux + vy*uy) / len_sq
                        
                        if 0.05 < t < 0.95:
                            # Projection point
                            px = float(first["x"]) + t * ux
                            py = float(first["y"]) + t * uy
                            perp_dist = math.sqrt((cx_val - px)**2 + (cy_val - py)**2)
                            if perp_dist < min(6.0, avg_spacing * 0.25):
                                has_intermediate = True
                                break
                                
                    if has_intermediate:
                        continue
                        
                    # Geometrical type classification based on angle
                    angle_deg = math.degrees(math.atan2(abs(tdy), abs(tdx)))
                    if angle_deg < 22.5:
                        edge_type = "horizontal"
                    elif angle_deg > 67.5:
                        edge_type = "vertical"
                    else:
                        edge_type = "diagonal"
                        
                    candidates.append((first, second, edge_type))

        edges = []
        
        # Ensure image is single-channel uint8
        if len(binary_image.shape) == 3:
            gray = cv2.cvtColor(binary_image, cv2.COLOR_BGR2GRAY)
        else:
            gray = binary_image.copy()

        h_img, w_img = gray.shape[:2]

        # 3. Test each candidate connection against preprocessed image pixels
        for dot_a, dot_b, edge_type in candidates:
            ax, ay = float(dot_a["x"]), float(dot_a["y"])
            bx, by = float(dot_b["x"]), float(dot_b["y"])
            
            dist = LineTracer._distance(ax, ay, bx, by)
            if dist < 2.0:
                continue

            # Skip the radius of the dots to avoid dot-pixel false positives
            # Default to radius of 6 if not present
            r_a = float(dot_a.get("radius", 6.0))
            r_b = float(dot_b.get("radius", 6.0))
            
            # The sampling segment starts slightly outside dot A and ends outside dot B
            d_start = r_a + 1.0
            d_end = dist - (r_b + 1.0)
            
            if d_start >= d_end:
                # Dots are very close or overlapping; sample the midpoint
                sample_distances = [dist / 2.0]
            else:
                # Sample 20 points along the connection line segment
                sample_count = 20
                sample_distances = [
                    d_start + (i / (sample_count - 1)) * (d_end - d_start)
                    for i in range(sample_count)
                ]

            hits = 0
            # Define search window size relative to the connection distance
            # Larger distances allow slightly wider tolerance for curved strokes
            # Use 5% of distance (capped at minimum 2px) to prevent leakage to neighboring strokes
            search_radius = max(2, int(round(dist * 0.05)))

            for d in sample_distances:
                # Compute coordinates of the sample point
                t = d / dist
                sx = ax + t * (bx - ax)
                sy = ay + t * (by - ay)
                
                # Check a local neighborhood for any white (255) pixels
                x_min = max(0, int(round(sx - search_radius)))
                x_max = min(w_img - 1, int(round(sx + search_radius)))
                y_min = max(0, int(round(sy - search_radius)))
                y_max = min(h_img - 1, int(round(sy + search_radius)))
                
                # If there's any active stroke pixel (255) in this window, count as a hit
                sub_matrix = gray[y_min:y_max+1, x_min:x_max+1]
                if np.any(sub_matrix == 255):
                    hits += 1

            confidence = hits / len(sample_distances)

            # Establish connection if confidence meets threshold
            # Using 0.60 as threshold for robust detection of curves and slight gaps
            if confidence >= 0.60:
                edges.append({
                    "from": {
                        "row": int(dot_a["row"]),
                        "column": int(dot_a["column"])
                    },
                    "to": {
                        "row": int(dot_b["row"]),
                        "column": int(dot_b["column"])
                    },
                    "type": edge_type,
                    "distance": round(dist, 2),
                    "stroke_detected": True,
                    "confidence": round(confidence, 3)
                })

        # 4. Count edge types and compute statistics
        horizontal_count = sum(1 for e in edges if e["type"] == "horizontal")
        vertical_count = sum(1 for e in edges if e["type"] == "vertical")
        diagonal_count = sum(1 for e in edges if e["type"] == "diagonal")
        
        avg_confidence = 0.0
        if edges:
            avg_confidence = round(sum(e["confidence"] for e in edges) / len(edges), 3)

        return {
            "success": True,
            "node_count": len(nodes),
            "edge_count": len(edges),
            "nodes": nodes,
            "edges": edges,
            "metadata": {
                "total_nodes": len(nodes),
                "total_edges": len(edges),
                "horizontal_edges": horizontal_count,
                "vertical_edges": vertical_count,
                "diagonal_edges": diagonal_count,
                "avg_confidence": avg_confidence
            }
        }
