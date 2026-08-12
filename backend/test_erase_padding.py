import cv2
import numpy as np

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

def test_padded(img_path):
    img = cv2.imread(img_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    from services.dot_detector import DotDetector
    detection = DotDetector.detect_dots(binary)
    dots = detection["dots"]
    
    curve_mask = binary.copy()
    for dot in dots:
        cx, cy = dot["x"], dot["y"]
        r_est = estimate_true_radius(binary, cx, cy)
        erase_r = max(2, int(round(r_est)) + 1)
        cv2.circle(curve_mask, (int(round(cx)), int(round(cy))), erase_r, 0, -1)
        
    skel = np.zeros(curve_mask.shape, dtype=np.uint8)
    element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
    img_skel = curve_mask.copy()
    while True:
        eroded = cv2.erode(img_skel, element)
        temp = cv2.dilate(eroded, element)
        temp = cv2.subtract(img_skel, temp)
        skel = cv2.bitwise_or(skel, temp)
        img_skel = eroded.copy()
        if cv2.countNonZero(img_skel) == 0:
            break
            
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(skel)
    large_components = [i for i in range(1, num_labels) if stats[i, cv2.CC_STAT_AREA] >= 40]
    print(f"Image {img_path}: large components (area>=40) = {len(large_components)} of total = {num_labels-1}")

test_padded("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
test_padded("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/extracted_clean_original.png")
