import math


class KolamPathAnalyzer:

    @staticmethod
    def analyze(grid_analysis, stroke_analysis=None):
        """
        Analyze the reconstructed Kolam grid and determine
        likely connections between neighboring dots.

        Stroke components are used as geometric evidence for
        deciding whether a connection between two neighboring
        dots actually exists.
        """

        if not grid_analysis:
            raise ValueError("Grid analysis is empty.")

        grid = grid_analysis.get("grid", [])

        if not grid:
            raise ValueError("Grid data is empty.")

        # ==========================================================
        # 1. Convert grid dots into nodes
        # ==========================================================

        nodes = []

        for row in grid:
            for dot in row:

                nodes.append({
                    "row": int(dot["row"]),
                    "column": int(dot["column"]),
                    "x": float(dot["x"]),
                    "y": float(dot["y"])
                })

        # ==========================================================
        # 2. Stroke information
        # ==========================================================

        components = []

        if stroke_analysis:
            components = stroke_analysis.get(
                "components",
                []
            )

        # ==========================================================
        # 3. Geometry helpers
        # ==========================================================

        def distance(x1, y1, x2, y2):
            return math.sqrt(
                (x2 - x1) ** 2 +
                (y2 - y1) ** 2
            )

        def point_to_segment_distance(
            px,
            py,
            ax,
            ay,
            bx,
            by
        ):
            """
            Minimum distance from point P to segment AB.
            """

            vx = bx - ax
            vy = by - ay

            wx = px - ax
            wy = py - ay

            length_squared = (
                vx * vx +
                vy * vy
            )

            if length_squared <= 0:
                return distance(
                    px,
                    py,
                    ax,
                    ay
                )

            t = (
                wx * vx +
                wy * vy
            ) / length_squared

            t = max(
                0.0,
                min(1.0, t)
            )

            closest_x = ax + t * vx
            closest_y = ay + t * vy

            return distance(
                px,
                py,
                closest_x,
                closest_y
            )

        def segment_box_overlap(
            ax,
            ay,
            bx,
            by,
            rx,
            ry,
            rw,
            rh
        ):
            """
            Estimate how much of the candidate segment
            lies inside the component bounding box.
            """

            segment_length = distance(
                ax,
                ay,
                bx,
                by
            )

            if segment_length <= 0:
                return 0.0

            sample_count = 51
            inside = 0

            for i in range(sample_count):

                t = i / float(
                    sample_count - 1
                )

                x = ax + t * (bx - ax)
                y = ay + t * (by - ay)

                if (
                    rx <= x <= rx + rw
                    and
                    ry <= y <= ry + rh
                ):
                    inside += 1

            return inside / float(sample_count)

        # ==========================================================
        # 4. Component support
        # ==========================================================

        def component_support(
            component,
            a,
            b
        ):
            """
            Calculate how strongly a stroke component supports
            the candidate connection between dots A and B.
            """

            if not component:
                return 0.0

            centroid = component.get(
                "centroid"
            )

            bounding_box = component.get(
                "bounding_box"
            )

            if not bounding_box:
                return 0.0

            ax = float(a["x"])
            ay = float(a["y"])

            bx = float(b["x"])
            by = float(b["y"])

            segment_length = distance(
                ax,
                ay,
                bx,
                by
            )

            if segment_length <= 0:
                return 0.0

            # ------------------------------------------------------
            # Bounding box
            # ------------------------------------------------------

            box_x = float(
                bounding_box.get("x", 0)
            )

            box_y = float(
                bounding_box.get("y", 0)
            )

            box_w = float(
                bounding_box.get("width", 0)
            )

            box_h = float(
                bounding_box.get("height", 0)
            )

            if box_w <= 0 or box_h <= 0:
                return 0.0

            # ------------------------------------------------------
            # 1. Segment / bounding-box overlap
            # ------------------------------------------------------

            overlap = segment_box_overlap(
                ax,
                ay,
                bx,
                by,
                box_x,
                box_y,
                box_w,
                box_h
            )

            overlap_score = min(
                1.0,
                overlap * 1.5
            )

            # ------------------------------------------------------
            # 2. Centroid evidence
            # ------------------------------------------------------

            centroid_score = 0.0

            if centroid:

                cx = float(
                    centroid.get("x", 0)
                )

                cy = float(
                    centroid.get("y", 0)
                )

                centroid_distance = (
                    point_to_segment_distance(
                        cx,
                        cy,
                        ax,
                        ay,
                        bx,
                        by
                    )
                )

                centroid_tolerance = max(
                    7.0,
                    segment_length * 0.20
                )

                if (
                    centroid_distance <=
                    centroid_tolerance
                ):

                    centroid_score = (
                        1.0 -
                        (
                            centroid_distance /
                            centroid_tolerance
                        )
                    )

            # ------------------------------------------------------
            # 3. Bounding-box proximity
            # ------------------------------------------------------

            corners = [
                (box_x, box_y),
                (
                    box_x + box_w,
                    box_y
                ),
                (
                    box_x,
                    box_y + box_h
                ),
                (
                    box_x + box_w,
                    box_y + box_h
                )
            ]

            corner_distances = []

            for px, py in corners:

                corner_distances.append(
                    point_to_segment_distance(
                        px,
                        py,
                        ax,
                        ay,
                        bx,
                        by
                    )
                )

            nearest_corner_distance = min(
                corner_distances
            )

            box_tolerance = max(
                7.0,
                segment_length * 0.15
            )

            box_score = 0.0

            if (
                nearest_corner_distance <=
                box_tolerance
            ):

                box_score = (
                    1.0 -
                    (
                        nearest_corner_distance /
                        box_tolerance
                    )
                )

            # ------------------------------------------------------
            # 4. Component size sanity check
            # ------------------------------------------------------

            component_area = float(
                component.get(
                    "area",
                    0
                )
            )

            size_score = 0.0

            if component_area >= 5:

                # Avoid allowing extremely tiny components
                # to create connections.
                size_score = min(
                    1.0,
                    component_area / 50.0
                )

            # ------------------------------------------------------
            # Combine evidence
            # ------------------------------------------------------

            score = max(
                overlap_score,
                centroid_score * 0.50,
                box_score * 0.35
            )

            # Tiny components cannot provide strong evidence.
            if size_score < 0.20:
                score *= 0.5

            return max(
                0.0,
                min(
                    1.0,
                    score
                )
            )

        # ==========================================================
        # 5. Find strongest stroke support
        # ==========================================================

        def stroke_supports_connection(a, b):

            best_score = 0.0

            for component in components:

                score = component_support(
                    component,
                    a,
                    b
                )

                if score > best_score:
                    best_score = score

            # Stronger threshold than the old 0.05.
            supported = (
                best_score >= 0.30
            )

            return (
                supported,
                round(
                    best_score,
                    3
                )
            )

        # ==========================================================
        # 6. Edge storage
        # ==========================================================

        edges = []

        edge_keys = set()

        # ==========================================================
        # 7. Add edge
        # ==========================================================

        def add_edge(
            a,
            b,
            edge_type
        ):

            key_a = (
                int(a["row"]),
                int(a["column"])
            )

            key_b = (
                int(b["row"]),
                int(b["column"])
            )

            edge_key = tuple(
                sorted([
                    key_a,
                    key_b
                ])
            )

            # Prevent duplicate edge.
            if edge_key in edge_keys:
                return

            dx = (
                float(b["x"]) -
                float(a["x"])
            )

            dy = (
                float(b["y"]) -
                float(a["y"])
            )

            edge_distance = math.sqrt(
                dx * dx +
                dy * dy
            )

            supported, confidence = (
                stroke_supports_connection(
                    a,
                    b
                )
            )

            if not supported:
                return

            edges.append({

                "from": {
                    "row": int(a["row"]),
                    "column": int(a["column"])
                },

                "to": {
                    "row": int(b["row"]),
                    "column": int(b["column"])
                },

                "type": edge_type,

                "distance": round(
                    edge_distance,
                    2
                ),

                "stroke_detected": True,

                "confidence": confidence
            })

            edge_keys.add(
                edge_key
            )

        # ==========================================================
        # 8. Horizontal connections
        # ==========================================================

        for row in grid:

            for i in range(
                len(row) - 1
            ):

                a = row[i]
                b = row[i + 1]

                # Only neighboring columns.
                if (
                    abs(
                        int(a["column"]) -
                        int(b["column"])
                    ) != 1
                ):
                    continue

                add_edge(
                    a,
                    b,
                    "horizontal"
                )

        # ==========================================================
        # 9. Vertical connections
        # ==========================================================

        for row_index in range(
            len(grid) - 1
        ):

            current_row = grid[
                row_index
            ]

            next_row = grid[
                row_index + 1
            ]

            for a in current_row:

                for b in next_row:

                    if (
                        int(a["column"]) !=
                        int(b["column"])
                    ):
                        continue

                    if (
                        abs(
                            int(a["row"]) -
                            int(b["row"])
                        ) != 1
                    ):
                        continue

                    add_edge(
                        a,
                        b,
                        "vertical"
                    )

        # ==========================================================
        # 10. Diagonal connections
        # ==========================================================

        for row_index in range(
            len(grid) - 1
        ):

            current_row = grid[
                row_index
            ]

            next_row = grid[
                row_index + 1
            ]

            for a in current_row:

                for b in next_row:

                    row_difference = abs(
                        int(a["row"]) -
                        int(b["row"])
                    )

                    column_difference = abs(
                        int(a["column"]) -
                        int(b["column"])
                    )

                    # Must be immediately adjacent rows.
                    if row_difference != 1:
                        continue

                    # Must be immediately adjacent columns.
                    if column_difference != 1:
                        continue

                    add_edge(
                        a,
                        b,
                        "diagonal"
                    )

        # ==========================================================
        # 11. Statistics
        # ==========================================================

        horizontal_edges = [
            edge
            for edge in edges
            if edge["type"] == "horizontal"
        ]

        vertical_edges = [
            edge
            for edge in edges
            if edge["type"] == "vertical"
        ]

        diagonal_edges = [
            edge
            for edge in edges
            if edge["type"] == "diagonal"
        ]

        # ==========================================================
        # 12. Return result
        # ==========================================================

        return {

            "success": True,

            "node_count": len(
                nodes
            ),

            "edge_count": len(
                edges
            ),

            "horizontal_edges": len(
                horizontal_edges
            ),

            "vertical_edges": len(
                vertical_edges
            ),

            "diagonal_edges": len(
                diagonal_edges
            ),

            "stroke_component_count": len(
                components
            ),

            "nodes": nodes,

            "edges": edges,

            "message": (
                "Kolam path analysis completed "
                "using geometric stroke support."
            )
        }