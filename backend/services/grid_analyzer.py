import math
from typing import List, Dict, Optional


class GridAnalyzer:
    """
    Analyzes detected Kolam dots and reconstructs their grid structure.

    Input:
        A list of detected dots in the format:

        [
            {"x": 160.31, "y": 33.20, "radius": 8.63},
            {"x": 159.91, "y": 62.66, "radius": 13.50},
            ...
        ]

    Output:
        Grid information including:
        - ordered dots
        - rows
        - columns
        - row/column assignments
        - spacing
        - neighboring dots
    """

    @staticmethod
    def _distance(dot1: Dict, dot2: Dict) -> float:
        """Calculate Euclidean distance between two dots."""

        dx = dot1["x"] - dot2["x"]
        dy = dot1["y"] - dot2["y"]

        return math.sqrt(dx * dx + dy * dy)

    @staticmethod
    def _group_coordinates(
        dots: List[Dict],
        axis: str,
        tolerance: float
    ) -> List[List[Dict]]:
        """
        Group dots into approximate rows or columns.

        axis = "y" -> rows
        axis = "x" -> columns
        """

        if not dots:
            return []

        sorted_dots = sorted(
            dots,
            key=lambda dot: dot[axis]
        )

        groups = []
        current_group = [sorted_dots[0]]

        for dot in sorted_dots[1:]:

            current_center = sum(
                item[axis]
                for item in current_group
            ) / len(current_group)

            if abs(dot[axis] - current_center) <= tolerance:
                current_group.append(dot)

            else:
                groups.append(current_group)
                current_group = [dot]

        groups.append(current_group)

        return groups

    @staticmethod
    def _calculate_spacing(values: List[float]) -> Optional[float]:
        """
        Calculate median spacing between coordinate values.
        """

        if len(values) < 2:
            return None

        values = sorted(values)

        differences = []

        for first, second in zip(
            values[:-1],
            values[1:]
        ):
            difference = second - first

            if difference > 2:
                differences.append(difference)

        if not differences:
            return None

        differences.sort()

        middle = len(differences) // 2

        if len(differences) % 2 == 0:
            return (
                differences[middle - 1]
                + differences[middle]
            ) / 2

        return differences[middle]

    @staticmethod
    def _assign_grid_positions(
        rows: List[List[Dict]],
        columns: List[List[Dict]]
    ) -> List[Dict]:
        """
        Assign row and column indices to each detected dot.
        """

        result = []

        for row_index, row in enumerate(rows):

            # Sort dots in this row from left to right
            row_sorted = sorted(
                row,
                key=lambda dot: dot["x"]
            )

            for column_index, dot in enumerate(row_sorted):

                result.append({
                    "x": dot["x"],
                    "y": dot["y"],
                    "radius": dot["radius"],
                    "row": row_index,
                    "column": column_index
                })

        return result

    @staticmethod
    def _find_neighbors(
        dots: List[Dict],
        spacing: Optional[float]
    ) -> List[Dict]:
        """
        Find nearby dots.

        Two dots are considered neighbors when their
        distance is reasonably close to the estimated
        grid spacing.
        """

        if not dots or spacing is None:
            return dots

        neighbor_distance = spacing * 1.5

        result = []

        for index, dot in enumerate(dots):

            neighbors = []

            for other_index, other in enumerate(dots):

                if index == other_index:
                    continue

                distance = GridAnalyzer._distance(
                    dot,
                    other
                )

                if distance <= neighbor_distance:
                    neighbors.append({
                        "index": other_index,
                        "distance": round(
                            distance,
                            2
                        )
                    })

            updated_dot = dict(dot)
            updated_dot["neighbors"] = neighbors

            result.append(updated_dot)

        return result

    @staticmethod
    def analyze(
        dots: List[Dict]
    ) -> Dict:
        """
        Analyze detected Kolam dots and reconstruct
        their grid structure.
        """

        # -------------------------------------------------
        # 1. Validate input
        # -------------------------------------------------

        if not dots:
            return {
                "success": False,
                "dot_count": 0,
                "rows": 0,
                "columns": 0,
                "row_spacing": None,
                "column_spacing": None,
                "avg_spacing": None,
                "grid": [],
                "message": "No dots were detected."
            }

        # -------------------------------------------------
        # 2. Clean coordinates
        # -------------------------------------------------

        clean_dots = []

        for dot in dots:

            if "x" not in dot or "y" not in dot:
                continue

            clean_dots.append({
                "x": float(dot["x"]),
                "y": float(dot["y"]),
                "radius": float(
                    dot.get("radius", 5)
                )
            })

        if not clean_dots:
            return {
                "success": False,
                "dot_count": 0,
                "rows": 0,
                "columns": 0,
                "row_spacing": None,
                "column_spacing": None,
                "avg_spacing": None,
                "grid": [],
                "message": "No valid dot coordinates were provided."
            }

        # -------------------------------------------------
        # 3. Estimate initial spacing
        # -------------------------------------------------

        x_values = [
            dot["x"]
            for dot in clean_dots
        ]

        y_values = [
            dot["y"]
            for dot in clean_dots
        ]

        column_spacing = GridAnalyzer._calculate_spacing(
            x_values
        )

        row_spacing = GridAnalyzer._calculate_spacing(
            y_values
        )

        spacing_candidates = [
            value
            for value in (
                column_spacing,
                row_spacing
            )
            if value is not None
        ]

        if spacing_candidates:

            avg_spacing = sum(
                spacing_candidates
            ) / len(spacing_candidates)

        else:
            avg_spacing = None

        # -------------------------------------------------
        # 4. Determine grouping tolerance
        # -------------------------------------------------

        if row_spacing is not None:
            row_tolerance = max(
                6.0,
                row_spacing * 0.35
            )
        elif avg_spacing is not None:
            row_tolerance = max(
                6.0,
                avg_spacing * 0.35
            )
        else:
            row_tolerance = 10.0

        if column_spacing is not None:
            column_tolerance = max(
                6.0,
                column_spacing * 0.35
            )
        elif avg_spacing is not None:
            column_tolerance = max(
                6.0,
                avg_spacing * 0.35
            )
        else:
            column_tolerance = 10.0

        # -------------------------------------------------
        # 5. Group dots into rows
        # -------------------------------------------------

        row_groups = GridAnalyzer._group_coordinates(
            clean_dots,
            "y",
            row_tolerance
        )

        # -------------------------------------------------
        # 6. Group dots into columns
        # -------------------------------------------------

        column_groups = GridAnalyzer._group_coordinates(
            clean_dots,
            "x",
            column_tolerance
        )

        # -------------------------------------------------
        # 7. Sort rows top-to-bottom
        # -------------------------------------------------

        row_groups.sort(
            key=lambda group: sum(
                dot["y"]
                for dot in group
            ) / len(group)
        )

        # -------------------------------------------------
        # 8. Sort columns left-to-right
        # -------------------------------------------------

        column_groups.sort(
            key=lambda group: sum(
                dot["x"]
                for dot in group
            ) / len(group)
        )

        # -------------------------------------------------
        # 9. Assign grid positions
        # -------------------------------------------------

        positioned_dots = (
            GridAnalyzer._assign_grid_positions(
                row_groups,
                column_groups
            )
        )

        # -------------------------------------------------
        # 10. Find neighboring dots
        # -------------------------------------------------

        positioned_dots = (
            GridAnalyzer._find_neighbors(
                positioned_dots,
                avg_spacing
            )
        )

        # -------------------------------------------------
        # 11. Build grid representation
        # -------------------------------------------------

        grid = []

        for row_index, row in enumerate(row_groups):

            row_sorted = sorted(
                row,
                key=lambda dot: dot["x"]
            )

            grid_row = []

            for column_index, dot in enumerate(row_sorted):

                grid_row.append({
                    "row": row_index,
                    "column": column_index,
                    "x": round(dot["x"], 2),
                    "y": round(dot["y"], 2)
                })

            grid.append(grid_row)

        # -------------------------------------------------
        # 12. Bounding box
        # -------------------------------------------------

        xs = [
            dot["x"]
            for dot in clean_dots
        ]

        ys = [
            dot["y"]
            for dot in clean_dots
        ]

        bounding_box = {
            "x_min": round(min(xs), 2),
            "y_min": round(min(ys), 2),
            "x_max": round(max(xs), 2),
            "y_max": round(max(ys), 2),
            "width": round(
                max(xs) - min(xs),
                2
            ),
            "height": round(
                max(ys) - min(ys),
                2
            )
        }

        # -------------------------------------------------
        # 13. Return result
        # -------------------------------------------------

        return {
            "success": True,
            "dot_count": len(clean_dots),
            "rows": len(row_groups),
            "columns": len(column_groups),
            "row_spacing": (
                round(row_spacing, 2)
                if row_spacing is not None
                else None
            ),
            "column_spacing": (
                round(column_spacing, 2)
                if column_spacing is not None
                else None
            ),
            "avg_spacing": (
                round(avg_spacing, 2)
                if avg_spacing is not None
                else None
            ),
            "dots": positioned_dots,
            "grid": grid,
            "bounding_box": bounding_box,
            "message": "Grid reconstruction completed successfully."
        }