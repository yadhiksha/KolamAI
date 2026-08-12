import cv2
import numpy as np

def estimate_true_radius(binary, cx, cy):
    h, w = binary.shape
    cx_i, cy_i = int(round(cx)), int(round(cy))
    # If the center pixel is already 0, the dot is either empty or not resolved.
    # We look in a 3x3 neighborhood around (cx_i, cy_i) to find any white pixel to start from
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
            return 3.0 # Fallback default
            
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

def test_true_radius_otsu(img_path, out_name):
    img = cv2.imread(img_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    
    # Use Otsu to get binary image
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Detect dots
    from services.dot_detector import DotDetector
    detection = DotDetector.detect_dots(binary)
    dots = detection["dots"]
    
    curve_mask = binary.copy()
    est_radii = []
    for dot in dots:
        cx, cy = dot["x"], dot["y"]
        r_est = estimate_true_radius(binary, cx, cy)
        est_radii.append(r_est)
        # Erase using the estimated radius
        cv2.circle(curve_mask, (int(round(cx)), int(round(cy))), int(round(r_est)), 0, -1)
        
    print(f"Otsu Image {img_path}: Mean estimated radius = {np.mean(est_radii):.2f}, Min = {np.min(est_radii)}, Max = {np.max(est_radii)}")
    
    # Skeletonize curve_mask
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
    print(f"  Skeleton: large components (area>=40) = {len(large_components)} of total = {num_labels-1}")
    
    # Save files
    cv2.imwrite(f"C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/{out_name}_otsu_curve_mask.png", curve_mask)
    cv2.imwrite(f"C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/{out_name}_otsu_skel.png", skel)

test_true_radius_otsu("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg", "kolam3")
test_true_radius_otsu("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/extracted_clean_original.png", "small")
