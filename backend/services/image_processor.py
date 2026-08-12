import cv2
import numpy as np
import base64

class ImageProcessor:
    @staticmethod
    def process_image(image_bytes: bytes) -> dict:
        """
        Processes raw image bytes: decodes, grayscales, resizes, blurs, and threshold-segments 
        the image to output white lines (255) on a black background (0).
        
        Returns:
            dict: {
                "success": bool,
                "original_width": int,
                "original_height": int,
                "processed_width": int,
                "processed_height": int,
                "processed_base64": str,
                "background_type": str
            }
        """
        # Convert bytes to numpy array and decode image using OpenCV
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise ValueError("Failed to decode image. Invalid or corrupted image format.")
            
        # 1. Capture original dimensions
        orig_h, orig_w = img.shape[:2]
        
        # 2. Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # 3. Resize large images while maintaining aspect ratio (max dimension = 800px)
        max_dim = 800
        if max(orig_h, orig_w) > max_dim:
            if orig_h > orig_w:
                new_h = max_dim
                new_w = int(orig_w * (max_dim / orig_h))
            else:
                new_w = max_dim
                new_h = int(orig_h * (max_dim / orig_w))
            gray = cv2.resize(gray, (new_w, new_h), interpolation=cv2.INTER_AREA)
        else:
            new_h, new_w = orig_h, orig_w
            
        # 4. Noise reduction via light Gaussian blur
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        
        # 5. Smart global intensity analysis to determine background color
        # This is extremely robust to screenshots with white borders/margins
        mean_intensity = np.mean(blurred)
        
        # 6. Apply Otsu thresholding
        # Goal: Output white strokes (255) on a black background (0)
        if mean_intensity > 127:
            # Light background, dark lines (e.g. pencil/pen on paper)
            # Invert threshold so lines become white
            background_type = "light"
            _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        else:
            # Dark background, light lines (traditional rice powder on floor/board)
            # Normal threshold so lines remain white
            background_type = "dark"
            _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
        # 7. Convert processed image back to PNG and encode in Base64
        success, encoded_img = cv2.imencode('.png', binary)
        if not success:
            raise RuntimeError("Failed to encode processed binary image to PNG format.")
            
        base64_data = base64.b64encode(encoded_img).decode('utf-8')
        processed_data_url = f"data:image/png;base64,{base64_data}"
        
        return {
            "success": True,
            "original_width": orig_w,
            "original_height": orig_h,
            "processed_width": new_w,
            "processed_height": new_h,
            "processed_base64": processed_data_url,
            "background_type": background_type
        }
