import cv2
import numpy as np

def run_adaptive(img_path, out_prefix):
    img = cv2.imread(img_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    
    # Border analysis
    border_pixels = np.concatenate([
        blurred[0, :], blurred[-1, :], blurred[:, 0], blurred[:, -1]
    ])
    mean_border = np.mean(border_pixels)
    
    # We want white lines (255) on black background (0)
    if mean_border > 127:
        # Light background, dark lines -> invert
        # Dark lines are lower intensity than light background.
        # adaptiveThreshold with THRESH_BINARY_INV will make pixels below the local threshold white (255)
        # which is exactly what we want!
        binary = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, 21, 10
        )
    else:
        # Dark background, light lines -> do not invert
        # Light lines are higher intensity than dark background.
        # adaptiveThreshold with THRESH_BINARY will make pixels above the local threshold white (255)
        binary = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 21, 10
        )
        
    cv2.imwrite(f"C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/{out_prefix}_adaptive.png", binary)

run_adaptive("C:/Users/Yadhiksha M/Downloads/kolam 3.jpg", "kolam3")
run_adaptive("C:/Users/Yadhiksha M/.gemini/antigravity/brain/03fb6358-937a-488e-98e1-b4db6215c6fb/extracted_clean_original.png", "small")
print("Done")
