import cv2
import os

video_path = "C:/Users/Yadhiksha M/Videos/kolamvideo.mp4"
if not os.path.exists(video_path):
    print("Video does not exist at", video_path)
    exit(1)

cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS)
frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

print(f"Video loaded: {width}x{height}, {fps} fps, {frame_count} frames total")

# Dump every 10% of the video to view
artifact_dir = "C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb"
os.makedirs(artifact_dir, exist_ok=True)

step = max(1, frame_count // 10)
for i in range(10):
    frame_idx = i * step
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
    ret, frame = cap.read()
    if ret:
        out_path = os.path.join(artifact_dir, f"video_frame_{i}.png")
        cv2.imwrite(out_path, frame)
        print(f"Saved frame {frame_idx} to {out_path}")

cap.release()
