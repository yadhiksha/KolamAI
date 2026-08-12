import cv2
import numpy as np
import math

img = cv2.imread("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/extracted_clean_original.png")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

for close_size in [5, 3, 1]:
    img_copy = binary.copy()
    if close_size > 1:
        close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_size, close_size))
        img_copy = cv2.morphologyEx(img_copy, cv2.MORPH_CLOSE, close_kernel)
        
    # Erase dots with a black circle of radius 3
    # Find dots from DotDetector first
    from services.dot_detector import DotDetector
    detection = DotDetector.detect_dots(binary)
    dots = detection["dots"]
    for dot in dots:
        cx_val = int(round(dot["x"]))
        cy_val = int(round(dot["y"]))
        cv2.circle(img_copy, (cx_val, cy_val), 3, 0, -1)
        
    # Skeletonize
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
    large_components = [i for i in range(1, num_labels) if stats[i, cv2.CC_STAT_AREA] >= 40]
    
    print(f"Closing size={close_size}: total components={num_labels-1}, large components (area>=40)={len(large_components)}")
    
    # Save skeleton visualization
    skel_vis = np.zeros((skel.shape[0], skel.shape[1], 3), dtype=np.uint8)
    skel_vis[skel == 255] = [255, 255, 255]
    for idx, label in enumerate(large_components):
        # Color each component differently
        color = [(idx*50)%256, (idx*80)%256, (idx*120 + 100)%256]
        skel_vis[labels == label] = color
        
    cv2.imwrite(f"C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/skel_close_{close_size}.png", skel_vis)
