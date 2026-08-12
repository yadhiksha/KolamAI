import cv2
import numpy as np

img = cv2.imread("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/video_frame_0.png")
h, w, _ = img.shape
print(f"Frame 0 size: {w}x{h}")

# Search for the black box of the ORIGINAL IMAGE in the left half of the screen
left_half = img[:, :w//2]
gray = cv2.cvtColor(left_half, cv2.COLOR_BGR2GRAY)

# In the clean frame, the black box of the original image should be pure black (0)
# Let's find contours of pixels < 10
_, thresh = cv2.threshold(gray, 10, 255, cv2.THRESH_BINARY_INV)

contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
print(f"Found {len(contours)} dark contours")

best_rect = None
max_area = 0
for cnt in contours:
    x, y, cw, ch = cv2.boundingRect(cnt)
    area = cw * ch
    if 50000 < area < 200000:  # The box should be around 300x270, at 1920x1008 it might be scaled
        aspect = cw / ch
        if 0.9 < aspect < 1.2:
            if area > max_area:
                max_area = area
                best_rect = (x, y, cw, ch)

if best_rect:
    x, y, cw, ch = best_rect
    print(f"Found original image rectangle: x={x}, y={y}, w={cw}, h={ch}")
    cropped = left_half[y:y+ch, x:x+cw]
    out_path = "C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/extracted_clean_original.png"
    cv2.imwrite(out_path, cropped)
    print("Saved clean original to:", out_path)
else:
    print("Failed to find clean original rectangle by thresholding.")
