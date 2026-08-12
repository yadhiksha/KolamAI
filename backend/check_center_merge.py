import cv2
import numpy as np

for size in [5, 3, 1]:
    img = cv2.imread(f"C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/skel_close_{size}.png")
    # Let's inspect the center of the image
    h, w, _ = img.shape
    center_color = img[h//2, w//2]
    print(f"Close size={size}: Center pixel color={center_color}")
