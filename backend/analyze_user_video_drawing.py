import cv2
import numpy as np

img0 = cv2.imread("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/video_frame_0.png")
img9 = cv2.imread("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/video_frame_9.png")

b0, g0, r0 = img0[:,:,0], img0[:,:,1], img0[:,:,2]
b9, g9, r9 = img9[:,:,0], img9[:,:,1], img9[:,:,2]

mask0 = (r0 > 120) & (g0 < 40) & (b0 < 40)
mask9 = (r9 > 120) & (g9 < 40) & (b9 < 40)

diff = mask9 & (~mask0)

# Save the diff as a red overlay on img0
overlay = img0.copy()
overlay[diff] = [0, 0, 255] # Red

cv2.imwrite("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/user_drawn_difference.png", overlay)
print("Difference image written.")
