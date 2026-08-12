import cv2
import numpy as np

video_path = "C:/Users/Yadhiksha M/Videos/Screen Recordings/Screen Recording 2026-08-12 175832.mp4"
cap = cv2.VideoCapture(video_path)

frame_idx = 0
red_pixels_history = []

while True:
    ret, frame = cap.read()
    if not ret:
        break
        
    # Crop to the left panel ("ORIGINAL IMAGE" region) where the user draws in Paint
    # Based on the screenshot, the left panel is roughly at x in [250, 450], y in [350, 750] (in 1920x1008 resolution)
    # Let's search for red pixels in the entire frame first to find where they are
    # Red in BGR: B < 50, G < 50, R > 100
    b = frame[:, :, 0]
    g = frame[:, :, 1]
    r = frame[:, :, 2]
    
    red_mask = (r > 120) & (g < 40) & (b < 40)
    y_indices, x_indices = np.where(red_mask)
    
    if len(x_indices) > 0:
        # Get the centroid or the median of the newly added red pixels
        cx = np.median(x_indices)
        cy = np.median(y_indices)
        red_pixels_history.append((frame_idx, cx, cy, len(x_indices)))
        
    frame_idx += 1

cap.release()

print(f"Total frames processed: {frame_idx}")
print(f"Red pixels detected in {len(red_pixels_history)} frames")

# Print some samples from history
for step in range(0, len(red_pixels_history), max(1, len(red_pixels_history) // 30)):
    f, x, y, count = red_pixels_history[step]
    print(f"Frame {f}: Center of red brush = ({x:.1f}, {y:.1f}), pixel count = {count}")
