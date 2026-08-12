import cv2
import numpy as np

img_path = "C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/.user_uploaded/media_1786534225639.png"
img = cv2.imread(img_path)
h, w, c = img.shape
print(f"Loaded image size: {w}x{h}")

# Print colors of pixels along a horizontal line in the middle of the image
mid_y = h // 2
for x in range(0, w, 20):
    b, g, r = img[mid_y, x]
    print(f"x={x}, y={mid_y} -> BGR=({b},{g},{r})")
