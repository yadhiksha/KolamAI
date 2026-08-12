import cv2
import numpy as np

img = cv2.imread("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, binary_img = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

# Test Morph Cross vs Morph Rect
for name, elem_type in [("CROSS", cv2.MORPH_CROSS), ("RECT", cv2.MORPH_RECT)]:
    img_copy = binary_img.copy()
    close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    img_copy = cv2.morphologyEx(img_copy, cv2.MORPH_CLOSE, close_kernel)
    
    skel = np.zeros(img_copy.shape, dtype=np.uint8)
    element = cv2.getStructuringElement(elem_type, (3, 3))
    while True:
        eroded = cv2.erode(img_copy, element)
        temp = cv2.dilate(eroded, element)
        temp = cv2.subtract(img_copy, temp)
        skel = cv2.bitwise_or(skel, temp)
        img_copy = eroded.copy()
        if cv2.countNonZero(img_copy) == 0:
            break
            
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(skel)
    print(f"Elem {name} => Skeleton components: {num_labels}")
