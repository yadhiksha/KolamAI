import cv2
import numpy as np


class StrokeDetector:

    @staticmethod
    def detect(binary_img, dots):
        """
        Detect Kolam stroke pixels while preserving thin curved strokes.

        Strategy:
        1. Convert input to a reliable binary ink mask.
        2. Remove only the interior of detected dots.
        3. Preserve nearby stroke pixels around each dot.
        4. Apply light gap-closing without aggressive opening.
        5. Remove only very small isolated noise.
        6. Extract connected stroke components.
        7. Return geometry useful for the PathAnalyzer.
        """

        if binary_img is None:
            raise ValueError("Binary image is empty.")

        if dots is None or len(dots) == 0:
            raise ValueError("Dot data is empty.")

        # --------------------------------------------------
        # 1. Ensure grayscale
        # --------------------------------------------------

        if len(binary_img.shape) == 3:
            gray = cv2.cvtColor(
                binary_img,
                cv2.COLOR_BGR2GRAY
            )
        else:
            gray = binary_img.copy()

        if gray.dtype != np.uint8:
            gray = cv2.normalize(
                gray,
                None,
                0,
                255,
                cv2.NORM_MINMAX
            ).astype(np.uint8)

        # --------------------------------------------------
        # 2. Create ink mask
        #
        # THRESH_BINARY_INV is used when the Kolam strokes
        # are dark on a light background.
        # --------------------------------------------------
        mean_val = np.mean(gray)
        if mean_val > 127:
            _, ink_mask = cv2.threshold(
                gray,
                0,
                255,
                cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
            )
        else:
            _, ink_mask = cv2.threshold(
                gray,
                0,
                255,
                cv2.THRESH_BINARY + cv2.THRESH_OTSU
            )

        # --------------------------------------------------
        # 3. Clean only tiny isolated noise
        #
        # Do NOT use MORPH_OPEN here because thin Kolam
        # strokes can easily disappear.
        # --------------------------------------------------

        small_kernel = np.ones(
            (2, 2),
            np.uint8
        )

        ink_mask = cv2.morphologyEx(
            ink_mask,
            cv2.MORPH_CLOSE,
            small_kernel,
            iterations=1
        )

        # --------------------------------------------------
        # 4. Remove detected dot interiors
        #
        # IMPORTANT:
        # Do not remove radius + 2 as before.
        #
        # That can erase actual Kolam strokes passing
        # close to the dots.
        #
        # We remove approximately the detected dot itself,
        # leaving a small surrounding area intact.
        # --------------------------------------------------

        stroke_mask = ink_mask.copy()

        for dot in dots:

            x = int(round(float(dot["x"])))
            y = int(round(float(dot["y"])))

            radius = float(
                dot.get("radius", 6.0)
            )

            # Remove the dot interior.
            #
            # Slightly smaller than the detected radius
            # so nearby stroke pixels survive.
            remove_radius = max(
                2,
                int(round(radius * 0.85))
            )

            cv2.circle(
                stroke_mask,
                (x, y),
                remove_radius,
                0,
                -1
            )

        # --------------------------------------------------
        # 5. Close small gaps in strokes
        #
        # Keep this light. Large kernels can merge
        # unrelated Kolam paths.
        # --------------------------------------------------

        close_kernel = cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE,
            (3, 3)
        )

        stroke_mask = cv2.morphologyEx(
            stroke_mask,
            cv2.MORPH_CLOSE,
            close_kernel,
            iterations=1
        )

        # --------------------------------------------------
        # 6. Remove only very small isolated components
        #
        # We deliberately use a small threshold because
        # Kolam strokes can be thin and fragmented.
        # --------------------------------------------------

        num_labels, labels, stats, centroids = (
            cv2.connectedComponentsWithStats(
                stroke_mask,
                connectivity=8
            )
        )

        cleaned_mask = np.zeros_like(
            stroke_mask
        )

        components = []

        minimum_area = 3

        for label in range(
            1,
            num_labels
        ):

            area = int(
                stats[
                    label,
                    cv2.CC_STAT_AREA
                ]
            )

            if area < minimum_area:
                continue

            x = int(
                stats[
                    label,
                    cv2.CC_STAT_LEFT
                ]
            )

            y = int(
                stats[
                    label,
                    cv2.CC_STAT_TOP
                ]
            )

            width = int(
                stats[
                    label,
                    cv2.CC_STAT_WIDTH
                ]
            )

            height = int(
                stats[
                    label,
                    cv2.CC_STAT_HEIGHT
                ]
            )

            centroid_x = float(
                centroids[label][0]
            )

            centroid_y = float(
                centroids[label][1]
            )

            # Preserve component.
            cleaned_mask[
                labels == label
            ] = 255

            # --------------------------------------------------
            # 7. Extract component pixel coordinates
            # --------------------------------------------------

            ys, xs = np.where(
                labels == label
            )

            pixels = []

            # Keep the JSON reasonably sized.
            # Every pixel is useful for later geometric
            # analysis, but cap extremely large components.
            max_pixels = 5000

            step = max(
                1,
                int(
                    len(xs) /
                    max_pixels
                )
            )

            for i in range(
                0,
                len(xs),
                step
            ):
                pixels.append({
                    "x": int(xs[i]),
                    "y": int(ys[i])
                })

            # --------------------------------------------------
            # 8. Component center-line information
            # --------------------------------------------------

            components.append({
                "label": label,

                "area": area,

                "bounding_box": {
                    "x": x,
                    "y": y,
                    "width": width,
                    "height": height
                },

                "centroid": {
                    "x": round(
                        centroid_x,
                        2
                    ),
                    "y": round(
                        centroid_y,
                        2
                    )
                },

                "pixels": pixels
            })

        # --------------------------------------------------
        # 9. Final stroke pixel count
        # --------------------------------------------------

        stroke_pixel_count = int(
            cv2.countNonZero(
                cleaned_mask
            )
        )

        # --------------------------------------------------
        # 10. Basic stroke bounding box
        # --------------------------------------------------

        stroke_bbox = None

        if stroke_pixel_count > 0:

            ys, xs = np.where(
                cleaned_mask > 0
            )

            if len(xs) > 0:

                x_min = int(
                    np.min(xs)
                )

                x_max = int(
                    np.max(xs)
                )

                y_min = int(
                    np.min(ys)
                )

                y_max = int(
                    np.max(ys)
                )

                stroke_bbox = {
                    "x": x_min,
                    "y": y_min,
                    "width": x_max - x_min + 1,
                    "height": y_max - y_min + 1
                }

        # --------------------------------------------------
        # 11. Return JSON-safe result
        # --------------------------------------------------

        return {
            "success": True,

            "stroke_pixel_count":
                stroke_pixel_count,

            "component_count":
                len(components),

            "components":
                components,

            "bounding_box":
                stroke_bbox,

            "message": (
                "Kolam stroke pixels detected "
                "with dot-preserving stroke extraction."
            )
        }