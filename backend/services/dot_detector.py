import cv2
import numpy as np
from typing import List, Dict, Tuple


class DotDetector:
    """
    Detect Pulli/dot/grid points in a binary Kolam image.

    Input:
        Kolam strokes/dots = white (255)
        Background = black (0)

    The detector identifies circular contours that are likely
    to represent Kolam dots.
    """

    @staticmethod
    def _filter_contours(
        contours: List[np.ndarray],
        hierarchy: np.ndarray
    ) -> List[Tuple[np.ndarray, Dict]]:
        """
        Filter contours that are likely Kolam dots.

        Uses the minimum enclosing circle together with the
        contour centroid to estimate a stable dot center.
        """

        candidates = []

        for cnt in contours:

            # -------------------------------------------------
            # 1. Calculate contour area
            # -------------------------------------------------

            area = cv2.contourArea(cnt)

            # Ignore extremely small/large contours
            if area < 20 or area > 500:
                continue

            # -------------------------------------------------
            # 2. Calculate perimeter
            # -------------------------------------------------

            perimeter = cv2.arcLength(cnt, True)

            if perimeter <= 0:
                continue

            # -------------------------------------------------
            # 3. Calculate circularity
            # -------------------------------------------------

            circularity = (
                4.0 * np.pi * area
                / (perimeter * perimeter)
            )

            # Keep reasonably circular contours
            if circularity < 0.60:
                continue

            # -------------------------------------------------
            # 4. Minimum enclosing circle
            # -------------------------------------------------

            (circle_x, circle_y), circle_radius = (
                cv2.minEnclosingCircle(cnt)
            )

            # Real Kolam dots should have a reasonable size
            if circle_radius < 4 or circle_radius > 20:
                continue

            # -------------------------------------------------
            # 5. Bounding rectangle
            # -------------------------------------------------

            x, y, w, h = cv2.boundingRect(cnt)

            if w <= 0 or h <= 0:
                continue

            # Check that the contour is reasonably round
            aspect_ratio = w / float(h)

            if aspect_ratio < 0.55 or aspect_ratio > 1.80:
                continue

            # -------------------------------------------------
            # 6. Calculate contour centroid
            # -------------------------------------------------

            moments = cv2.moments(cnt)

            if moments["m00"] == 0:
                continue

            centroid_x = (
                moments["m10"] / moments["m00"]
            )

            centroid_y = (
                moments["m01"] / moments["m00"]
            )

            # -------------------------------------------------
            # 7. Estimate final dot center
            #
            # Give more weight to the enclosing-circle center.
            # This helps when a Kolam stroke touches the dot.
            # -------------------------------------------------

            cx = (
                0.75 * circle_x
                + 0.25 * centroid_x
            )

            cy = (
                0.75 * circle_y
                + 0.25 * centroid_y
            )

            # -------------------------------------------------
            # 8. Store candidate
            # -------------------------------------------------

            properties = {
                "area": float(area),
                "circularity": float(circularity),
                "centroid": (
                    float(cx),
                    float(cy)
                ),
                "radius": float(circle_radius),
            }

            candidates.append(
                (cnt, properties)
            )

        return candidates

    @staticmethod
    def _group_by_axis(
        values: List[float],
        tolerance: float
    ) -> List[List[float]]:
        """
        Group coordinates into approximate rows/columns.
        """

        if not values:
            return []

        values = sorted(values)

        groups = []
        current = [values[0]]

        for value in values[1:]:

            if abs(value - current[-1]) <= tolerance:
                current.append(value)

            else:
                groups.append(current)
                current = [value]

        groups.append(current)

        return groups

    @staticmethod
    def detect_dots(
        binary_image: np.ndarray
    ) -> Dict:
        """
        Detect Kolam dots.

        Returns:
            dots
            dot_count
            rows
            columns
            avg_spacing
            bounding_box
        """

        # -----------------------------------------------------
        # 1. Ensure uint8
        # -----------------------------------------------------

        if binary_image.dtype != np.uint8:
            binary_image = binary_image.astype(np.uint8)

        # Make sure image is truly binary
        _, binary_image = cv2.threshold(
            binary_image,
            127,
            255,
            cv2.THRESH_BINARY
        )

        # -----------------------------------------------------
        # 2. Find contours
        # -----------------------------------------------------

        contours, hierarchy = cv2.findContours(
            binary_image,
            cv2.RETR_LIST,
            cv2.CHAIN_APPROX_SIMPLE
        )

        candidates = DotDetector._filter_contours(
            contours,
            hierarchy
        )

        # -----------------------------------------------------
        # 3. Remove very small candidates
        # -----------------------------------------------------

        candidates = [
            properties
            for _, properties in candidates
            if properties["radius"] >= 4
        ]

        # -----------------------------------------------------
        # 4. Sort largest first
        # -----------------------------------------------------

        candidates.sort(
            key=lambda p: p["radius"],
            reverse=True
        )

        # -----------------------------------------------------
        # 5. Remove duplicate detections
        # -----------------------------------------------------

        selected = []

        for candidate in candidates:

            cx, cy = candidate["centroid"]
            radius = candidate["radius"]

            duplicate = False

            for existing in selected:

                ex, ey = existing["centroid"]
                er = existing["radius"]

                distance = np.sqrt(
                    (cx - ex) ** 2
                    + (cy - ey) ** 2
                )

                # Dynamic duplicate threshold
                threshold = max(
                    5.0,
                    min(radius, er) * 0.9
                )

                if distance < threshold:
                    duplicate = True
                    break

            if not duplicate:
                selected.append(candidate)

        # -----------------------------------------------------
        # 6. Build final dot list
        # -----------------------------------------------------

        dots = []

        for candidate in selected:

            cx, cy = candidate["centroid"]
            radius = candidate["radius"]

            dots.append({
                "x": round(float(cx), 2),
                "y": round(float(cy), 2),
                "radius": round(float(radius), 2)
            })

        # Sort dots top-to-bottom, left-to-right
        dots.sort(
            key=lambda d: (
                d["y"],
                d["x"]
            )
        )

        dot_count = len(dots)

        # -----------------------------------------------------
        # 7. Extract coordinates
        # -----------------------------------------------------

        xs = [
            dot["x"]
            for dot in dots
        ]

        ys = [
            dot["y"]
            for dot in dots
        ]

        rows = None
        columns = None
        avg_spacing = None

        # -----------------------------------------------------
        # 8. Estimate spacing
        # -----------------------------------------------------

        if dot_count >= 2:

            x_values = sorted(xs)
            y_values = sorted(ys)

            x_diffs = [
                b - a
                for a, b in zip(
                    x_values[:-1],
                    x_values[1:]
                )
                if b - a > 2
            ]

            y_diffs = [
                b - a
                for a, b in zip(
                    y_values[:-1],
                    y_values[1:]
                )
                if b - a > 2
            ]

            median_x = (
                float(np.median(x_diffs))
                if x_diffs
                else None
            )

            median_y = (
                float(np.median(y_diffs))
                if y_diffs
                else None
            )

            # -------------------------------------------------
            # 9. Group approximate rows
            # -------------------------------------------------

            if median_y is not None:

                row_tolerance = max(
                    4.0,
                    median_y * 0.35
                )

                row_groups = (
                    DotDetector._group_by_axis(
                        y_values,
                        row_tolerance
                    )
                )

                rows = len(row_groups)

            # -------------------------------------------------
            # 10. Group approximate columns
            # -------------------------------------------------

            if median_x is not None:

                column_tolerance = max(
                    4.0,
                    median_x * 0.35
                )

                column_groups = (
                    DotDetector._group_by_axis(
                        x_values,
                        column_tolerance
                    )
                )

                columns = len(column_groups)

            # -------------------------------------------------
            # 11. Average spacing
            # -------------------------------------------------

            valid_spacing = []

            if median_x is not None:
                valid_spacing.append(median_x)

            if median_y is not None:
                valid_spacing.append(median_y)

            if valid_spacing:

                avg_spacing = round(
                    float(
                        np.mean(valid_spacing)
                    ),
                    2
                )

        elif dot_count == 1:

            rows = 1
            columns = 1
            avg_spacing = None

        # -----------------------------------------------------
        # 12. Bounding box
        # -----------------------------------------------------

        if xs and ys:

            x_min = min(xs)
            x_max = max(xs)

            y_min = min(ys)
            y_max = max(ys)

            bounding_box = {
                "x_min": round(x_min, 2),
                "y_min": round(y_min, 2),
                "width": round(
                    x_max - x_min,
                    2
                ),
                "height": round(
                    y_max - y_min,
                    2
                )
            }

        else:

            bounding_box = {
                "x_min": 0,
                "y_min": 0,
                "width": 0,
                "height": 0
            }

        # -----------------------------------------------------
        # 13. Return result
        # -----------------------------------------------------

        return {
            "dots": dots,
            "dot_count": dot_count,
            "rows": rows,
            "columns": columns,
            "avg_spacing": avg_spacing,
            "bounding_box": bounding_box
        }