import cv2
import numpy as np
from services.kolam_analyzer import KolamAnalyzer
from services.dot_detector import DotDetector
from services.grid_analyzer import GridAnalyzer
from services.line_tracer import LineTracer

img = cv2.imread("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
blurred = cv2.GaussianBlur(gray, (3, 3), 0)
# Otsu's thresholding
_, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

detection = DotDetector.detect_dots(binary)
dots = detection["dots"]
grid_analysis = GridAnalyzer.analyze(dots)

tracing_result = LineTracer.trace_connections(
    binary,
    dots,
    grid_analysis
)

analysis_result = KolamAnalyzer.analyze(
    tracing_result["nodes"],
    tracing_result["edges"],
    grid_analysis,
    binary
)

print(f"Otsu verification result: success={analysis_result['success']}")
if "tutorial" in analysis_result:
    print(f"Strokes generated: {len(analysis_result['tutorial'])}")
    for idx, stroke in enumerate(analysis_result["tutorial"][:5]):
        print(f"  Stroke {idx+1}: points={len(stroke['path_points'])}, highlighted_nodes={len(stroke['highlighted_nodes'])}")
else:
    print("No tutorial generated.")
