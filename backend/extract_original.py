import cv2
import numpy as np

# Load screenshot
img_path = "C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/.user_uploaded/media_1786534225639.png"
img = cv2.imread(img_path)

# Let's inspect the colors and shape of the screenshot
print("Screenshot shape:", img.shape)

# Based on the Paint window:
# The canvas of Paint starts below the toolbar.
# Let's find the black rectangle of the ORIGINAL IMAGE.
# In BGR, the background of the ORIGINAL IMAGE panel is a light gray/beige: B~230, G~230, R~230.
# The actual Kolam background is pure black: B=0, G=0, R=0.
# Let's find all black contours in the left half of the screenshot.
left_half = img[:, :img.shape[1]//2]
gray = cv2.cvtColor(left_half, cv2.COLOR_BGR2GRAY)

# Threshold to find pure black region
_, thresh = cv2.threshold(gray, 5, 255, cv2.THRESH_BINARY_INV)

contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
print(f"Found {len(contours)} pure black contours in left half")

best_cnt = None
max_area = 0
for cnt in contours:
    x, y, w, h = cv2.boundingRect(cnt)
    area = w * h
    # We expect the original image box to be around 300x270, so area > 50000
    if area > 50000 and area > max_area:
        # Check aspect ratio
        aspect = w / h
        if 0.8 < aspect < 1.3:
            max_area = area
            best_cnt = cnt

if best_cnt is not None:
    x, y, w, h = cv2.boundingRect(best_cnt)
    print(f"Detected ORIGINAL IMAGE bounding box: x={x}, y={y}, w={w}, h={h}")
    cropped = left_half[y:y+h, x:x+w]
    out_path = "C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/extracted_original.png"
    cv2.imwrite(out_path, cropped)
    print("Saved extracted original image to:", out_path)
else:
    print("Failed to detect original image bounding box")
