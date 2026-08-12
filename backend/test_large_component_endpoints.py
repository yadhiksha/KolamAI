import cv2
import numpy as np

def analyze_large_endpoints(img_path):
    img = cv2.imread(img_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
    
    img_copy = binary.copy()
    from services.dot_detector import DotDetector
    detection = DotDetector.detect_dots(binary)
    dots = detection["dots"]
    for dot in dots:
        cx_val = int(round(dot["x"]))
        cy_val = int(round(dot["y"]))
        cv2.circle(img_copy, (cx_val, cy_val), 3, 0, -1)
        
    skel = np.zeros(img_copy.shape, dtype=np.uint8)
    element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
    while True:
        eroded = cv2.erode(img_copy, element)
        temp = cv2.dilate(eroded, element)
        temp = cv2.subtract(img_copy, temp)
        skel = cv2.bitwise_or(skel, temp)
        img_copy = eroded.copy()
        if cv2.countNonZero(img_copy) == 0:
            break
            
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(skel)
    
    total_large_endpoints = 0
    large_components_count = 0
    
    for label in range(1, num_labels):
        area = stats[label, cv2.CC_STAT_AREA]
        if area >= 120:
            large_components_count += 1
            comp_pixels = set((x, y) for y, x in np.argwhere(labels == label))
            
            def get_neighbors(p, p_set):
                px, py = p
                candidates = [
                    (px - 1, py - 1), (px, py - 1), (px + 1, py - 1),
                    (px - 1, py),                   (px + 1, py),
                    (px - 1, py + 1), (px, py + 1), (px + 1, py + 1)
                ]
                return [c for c in candidates if c in p_set]
                
            endpoints = [p for p in comp_pixels if len(get_neighbors(p, comp_pixels)) == 1]
            total_large_endpoints += len(endpoints)
            print(f"  Component {label} (area={area}): endpoints={len(endpoints)}")
            
    print(f"Image: {img_path} -> Large components count={large_components_count}, Total large endpoints={total_large_endpoints}\n")

analyze_large_endpoints("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
analyze_large_endpoints("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/extracted_clean_original.png")
