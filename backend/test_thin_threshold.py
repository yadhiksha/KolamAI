import cv2
import numpy as np

img = cv2.imread("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/extracted_clean_original.png")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# Test Otsu
_, binary_otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

# Test manual threshold 160
_, binary_160 = cv2.threshold(gray, 160, 255, cv2.THRESH_BINARY)

# Test manual threshold 200
_, binary_200 = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)

# Test manual threshold 220
_, binary_220 = cv2.threshold(gray, 220, 255, cv2.THRESH_BINARY)

cv2.imwrite("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/bin_otsu.png", binary_otsu)
cv2.imwrite("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/bin_160.png", binary_160)
cv2.imwrite("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/bin_200.png", binary_200)
cv2.imwrite("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/bin_220.png", binary_220)

print("Threshold files written.")
