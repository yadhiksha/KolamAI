import cv2
import numpy as np

img = cv2.imread("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/extracted_clean_original.png")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# Resize to 301x274 (simulating the original uploaded image)
small_gray = cv2.resize(gray, (301, 274), interpolation=cv2.INTER_AREA)

# Preprocessing steps from ImageProcessor:
# 1. Gaussian blur (3x3)
blurred = cv2.GaussianBlur(small_gray, (3, 3), 0)

# 2. Otsu thresholding
_, binary_otsu = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

cv2.imwrite("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/bin_small_otsu.png", binary_otsu)

print("Small Otsu image written.")
