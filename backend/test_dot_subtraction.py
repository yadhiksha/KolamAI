import cv2
import numpy as np

def test_subtraction(img_path, out_name):
    img = cv2.imread(img_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
    
    # Detect dots
    from services.dot_detector import DotDetector
    detection = DotDetector.detect_dots(binary)
    dots = detection["dots"]
    
    # Create DOT MASK and subtract from binary image
    curve_mask = binary.copy()
    for dot in dots:
        cx, cy = dot["x"], dot["y"]
        r = dot.get("radius", 6.0) or 6.0
        # Erase dot completely using its detected radius
        cv2.circle(curve_mask, (int(round(cx)), int(round(cy))), int(round(r)), 0, -1)
        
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
            
    # Count components in the skeleton
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(skel)
    large_components = [i for i in range(1, num_labels) if stats[i, cv2.CC_STAT_AREA] >= 40]
    
    print(f"Image {img_path}: large components={len(large_components)} of total={num_labels-1}")
    
    # Save the skeleton and the curve mask
    cv2.imwrite(f"C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/{out_name}_curve_mask.png", curve_mask)
    cv2.imwrite(f"C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/{out_name}_skel.png", skel)

test_subtraction("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg", "kolam3")
test_subtraction("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/extracted_clean_original.png", "small")
