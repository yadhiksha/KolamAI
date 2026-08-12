import cv2
import numpy as np
import math
from services.dot_detector import DotDetector
from services.line_tracer import LineTracer
from services.grid_analyzer import GridAnalyzer
from services.kolam_stroke_generator import KolamStrokeGenerator

img = cv2.imread("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary_img = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

detection = DotDetector.detect_dots(binary_img)
grid_analysis = GridAnalyzer.analyze(detection["dots"])
tracing_result = LineTracer.trace_connections(binary_img, detection["dots"], grid_analysis)
dots = tracing_result["nodes"]
edges = tracing_result["edges"]

strokes = KolamStrokeGenerator.generate_strokes(
    dots=dots,
    edges=edges,
    binary_img=binary_img
)

print(f"Total dots: {len(dots)}")
print(f"Strokes count: {len(strokes)}")
print("Let's check the first stroke points that trigger collision:")
for s_idx, stroke in enumerate(strokes):
    pts = stroke["path_points"]
    for p_idx, pt in enumerate(pts):
        px, py = pt["x"], pt["y"]
        for dot in dots:
            dist = math.sqrt((px - dot["x"])**2 + (py - dot["y"])**2)
            if dist < 2.5:
                print(f"Stroke {s_idx} pt {p_idx}=({px:.2f}, {py:.2f}), dot row={dot['row']} col={dot['column']} center=({dot['x']:.2f}, {dot['y']:.2f}) dist={dist:.2f}")
