import os
import base64

import cv2
import numpy as np

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from services.image_processor import ImageProcessor
from services.dot_detector import DotDetector
from services.grid_analyzer import GridAnalyzer
from services.kolam_path_analyzer import KolamPathAnalyzer
from services.stroke_detector import StrokeDetector
from services.line_tracer import LineTracer
from services.kolam_analyzer import KolamAnalyzer


app = FastAPI(
    title="KolamAI API",
    description="Backend API for KolamAI project"
)


# ------------------------------------------------------------
# Configure CORS
# ------------------------------------------------------------

origins_env = os.getenv("ALLOWED_ORIGINS")

if origins_env:
    origins = [
        o.strip()
        for o in origins_env.split(",")
        if o.strip()
    ]
else:
    origins = [
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:3000",
    ]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------------------------------------------------
# Supported image types
# ------------------------------------------------------------

SUPPORTED_MIME_TYPES = [
    "image/png",
    "image/jpeg",
    "image/jpg",
]

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


# ------------------------------------------------------------
# Root endpoint
# ------------------------------------------------------------

@app.get("/")
def read_root():
    """Root endpoint for KolamAI API."""

    return {
        "message": "Welcome to KolamAI API"
    }


# ------------------------------------------------------------
# Health endpoint
# ------------------------------------------------------------

@app.get("/api/health")
def health_check():
    """Health check endpoint for checking connection status."""

    return {
        "status": "ok",
        "message": "KolamAI backend is running"
    }


# ------------------------------------------------------------
# Phase 2: Image Analysis / Preprocessing
# ------------------------------------------------------------

@app.post("/api/analyze")
async def analyze_image(file: UploadFile = File(...)):
    """
    Accepts an uploaded Kolam image file,
    validates it, and preprocesses it.
    """

    # 1. Validate content type
    if file.content_type not in SUPPORTED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported file format. "
                "Supported formats are: PNG, JPG, JPEG. "
                f"Received: {file.content_type}"
            )
        )

    try:

        # 2. Read bytes and validate file size
        contents = await file.read()

        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File is too large. Maximum size is 10 MB."
            )

        # 3. Process image
        proc_result = ImageProcessor.process_image(contents)

        # 4. Return response
        return {
            "success": True,

            "filename": file.filename,

            "original": {
                "width": proc_result["original_width"],
                "height": proc_result["original_height"],
                "format": file.content_type
            },

            "preprocessing": {
                "grayscale": True,
                "thresholding": True,
                "width": proc_result["processed_width"],
                "height": proc_result["processed_height"],
                "background_type": proc_result["background_type"]
            },

            "processed_image": proc_result["processed_base64"],

            "processed_url": proc_result["processed_base64"],

            "message": (
                "Kolam image uploaded and "
                "preprocessed successfully"
            )
        }

    except HTTPException as http_err:
        raise http_err

    except ValueError as val_err:
        raise HTTPException(
            status_code=400,
            detail=str(val_err)
        )

    except Exception as err:

        print(
            f"Error during preprocessing: {str(err)}"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Internal server error during "
                f"image preprocessing: {str(err)}"
            )
        )


# ------------------------------------------------------------
# Phase 3: Dot Detection Endpoint
# ------------------------------------------------------------

@app.post("/api/detect-dots")
async def detect_dots(file: UploadFile = File(...)):
    """
    Detect pulli/dot/grid points in a Kolam image.

    The image is first preprocessed using ImageProcessor,
    then DotDetector extracts dot coordinates.
    """

    # 1. Validate content type
    if file.content_type not in SUPPORTED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported file format. "
                "Supported formats are: PNG, JPG, JPEG. "
                f"Received: {file.content_type}"
            )
        )

    try:

        # 2. Read uploaded image
        contents = await file.read()

        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File is too large. Maximum size is 10 MB."
            )

        # 3. Preprocess image
        proc_result = ImageProcessor.process_image(
            contents
        )

        # 4. Decode processed Base64 image
        b64_str = (
            proc_result["processed_base64"]
            .split(",", 1)[1]
        )

        img_data = base64.b64decode(
            b64_str
        )

        nparr = np.frombuffer(
            img_data,
            np.uint8
        )

        binary_img = cv2.imdecode(
            nparr,
            cv2.IMREAD_GRAYSCALE
        )

        if binary_img is None:
            raise ValueError(
                "Failed to decode processed image."
            )

        # 5. Ensure binary image
        _, binary_img = cv2.threshold(
            binary_img,
            127,
            255,
            cv2.THRESH_BINARY
        )

        # 6. Detect dots
        detection = DotDetector.detect_dots(
            binary_img
        )

        # 7. Debug output
        print("=== DOT DETECTION DEBUG ===")

        print(
            "Processed image size:",
            binary_img.shape[1],
            "x",
            binary_img.shape[0]
        )

        print(
            "Detected dots:",
            detection["dots"]
        )

        print(
            "Dot count:",
            detection["dot_count"]
        )

        print("===========================")

        # 8. Return detection result
        return {
            "success": True,

            "image_width": (
                proc_result["processed_width"]
            ),

            "image_height": (
                proc_result["processed_height"]
            ),

            "dot_count": (
                detection["dot_count"]
            ),

            "rows": (
                detection["rows"]
            ),

            "columns": (
                detection["columns"]
            ),

            "avg_spacing": (
                detection["avg_spacing"]
            ),

            "dots": (
                detection["dots"]
            ),

            "bounding_box": (
                detection["bounding_box"]
            ),

            "message": (
                "Dot detection completed successfully."
            )
        }

    except HTTPException as http_err:
        raise http_err

    except Exception as err:

        print(
            f"Dot detection error: {str(err)}"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Dot detection error: {str(err)}"
            )
        )


# ------------------------------------------------------------
# Phase 4: Line/Stroke Tracing Endpoint
# ------------------------------------------------------------

@app.post("/api/trace-lines")
async def trace_lines(file: UploadFile = File(...)):
    """
    Trace actual stroke connections between dots in a Kolam image.
    
    The image is first preprocessed, dots are detected and aligned to a grid,
    and then LineTracer calculates active stroke connections.
    """
    # 1. Validate content type
    if file.content_type not in SUPPORTED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported file format. "
                "Supported formats are: PNG, JPG, JPEG. "
                f"Received: {file.content_type}"
            )
        )

    try:
        # 2. Read uploaded image bytes
        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File is too large. Maximum size is 10 MB."
            )

        # 3. Preprocess image using Phase 2 pipeline
        proc_result = ImageProcessor.process_image(contents)

        # 4. Decode preprocessed Base64 image
        b64_str = proc_result["processed_base64"].split(",", 1)[1]
        img_data = base64.b64decode(b64_str)
        nparr = np.frombuffer(img_data, np.uint8)
        binary_img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)

        if binary_img is None:
            raise ValueError("Failed to decode preprocessed image.")

        # Ensure binary image
        _, binary_img = cv2.threshold(
            binary_img,
            127,
            255,
            cv2.THRESH_BINARY
        )

        # 5. Detect dots using Phase 3 pipeline
        detection = DotDetector.detect_dots(binary_img)

        # 6. Analyze grid structure
        grid_analysis = GridAnalyzer.analyze(detection["dots"])

        # 7. Trace stroke connections
        tracing_result = LineTracer.trace_connections(
            binary_img,
            detection["dots"],
            grid_analysis
        )

        # 8. Return structured grid/path/line information
        return {
            "success": True,
            "node_count": tracing_result["node_count"],
            "edge_count": tracing_result["edge_count"],
            "nodes": tracing_result["nodes"],
            "edges": tracing_result["edges"],
            "metadata": tracing_result["metadata"],
            "image_width": proc_result["processed_width"],
            "image_height": proc_result["processed_height"],
            "message": "Kolam line tracing completed successfully."
        }

    except HTTPException as http_err:
        raise http_err

    except Exception as err:
        print(f"Line tracing error: {str(err)}")
        raise HTTPException(
            status_code=500,
            detail=f"Line tracing error: {str(err)}"
        )

# ------------------------------------------------------------
# Phase 5: Symmetry & Geometric Reconstruction Analysis Endpoint
# ------------------------------------------------------------

@app.post("/api/analyze-structure")
async def analyze_structure(file: UploadFile = File(...)):
    """
    Run full-pipeline structural, geometric, and symmetry analysis.
    
    Pipeline:
    1. Grayscale + smart background adaptive thresholding (Phase 2)
    2. Contour-based Pulli/dot detection (Phase 3)
    3. Grid fitting & row/col grouping (Phase 3 Grid Analysis)
    4. Distance-filtered intensity sampling tracing (Phase 4 Tracing)
    5. Symmetry & geometric reconstruction properties (Phase 5)
    """
    # 1. Validate content type
    if file.content_type not in SUPPORTED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported file format. "
                "Supported formats are: PNG, JPG, JPEG. "
                f"Received: {file.content_type}"
            )
        )

    try:
        # 2. Read raw bytes and validate file size
        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File is too large. Maximum size is 10 MB."
            )

        # 3. Preprocess image
        proc_result = ImageProcessor.process_image(contents)

        # 4. Decode preprocessed Base64 image
        b64_str = proc_result["processed_base64"].split(",", 1)[1]
        img_data = base64.b64decode(b64_str)
        nparr = np.frombuffer(img_data, np.uint8)
        binary_img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)

        if binary_img is None:
            raise ValueError("Failed to decode preprocessed image.")

        # Ensure binary image
        _, binary_img = cv2.threshold(
            binary_img,
            127,
            255,
            cv2.THRESH_BINARY
        )

        # 5. Detect dots
        detection = DotDetector.detect_dots(binary_img)

        # 6. Analyze grid structure
        grid_analysis = GridAnalyzer.analyze(detection["dots"])

        # 7. Trace stroke connections
        tracing_result = LineTracer.trace_connections(
            binary_img,
            detection["dots"],
            grid_analysis
        )

        # 8. Run symmetry & structural analysis (Phase 5)
        analysis_result = KolamAnalyzer.analyze(
            tracing_result["nodes"],
            tracing_result["edges"],
            grid_analysis,
            binary_img
        )

        if not analysis_result.get("success", False):
            return {
                "success": False,
                "message": analysis_result.get("message", "Failed to analyze Kolam structure.")
            }

        # 9. Return structured results
        return {
            "success": True,
            "grid": analysis_result["grid"],
            "symmetry": analysis_result["symmetry"],
            "geometry": analysis_result["geometry"],
            "graph": analysis_result["graph"],
            "nodes": tracing_result["nodes"],
            "edges": tracing_result["edges"],
            "tutorial": analysis_result.get("tutorial", []),
            "image_width": proc_result["processed_width"],
            "image_height": proc_result["processed_height"],
            "message": "Kolam structural analysis completed successfully."
        }

    except HTTPException as http_err:
        raise http_err

    except Exception as err:
        print(f"Structural analysis error: {str(err)}")
        raise HTTPException(
            status_code=500,
            detail=f"Structural analysis error: {str(err)}"
        )

# ------------------------------------------------------------
# Phase 4: Grid Analysis Endpoint
# ------------------------------------------------------------

@app.post("/api/analyze-grid")
async def analyze_grid(file: UploadFile = File(...)):
    """
    Analyze the dot/grid structure of a Kolam image.

    The image is first preprocessed using ImageProcessor,
    then DotDetector identifies the dots,
    and GridAnalyzer analyzes their arrangement.
    """

    # 1. Validate content type
    if file.content_type not in SUPPORTED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported file format. "
                "Supported formats are: PNG, JPG, JPEG. "
                f"Received: {file.content_type}"
            )
        )

    try:

        # ----------------------------------------------------
        # 2. Read uploaded image
        # ----------------------------------------------------

        contents = await file.read()

        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File is too large. Maximum size is 10 MB."
            )

        # ----------------------------------------------------
        # 3. Preprocess image
        # ----------------------------------------------------

        proc_result = ImageProcessor.process_image(
            contents
        )

        # ----------------------------------------------------
        # 4. Decode processed image
        # ----------------------------------------------------

        b64_str = (
            proc_result["processed_base64"]
            .split(",", 1)[1]
        )

        img_data = base64.b64decode(
            b64_str
        )

        nparr = np.frombuffer(
            img_data,
            np.uint8
        )

        binary_img = cv2.imdecode(
            nparr,
            cv2.IMREAD_GRAYSCALE
        )

        if binary_img is None:
            raise ValueError(
                "Failed to decode processed image."
            )

        # ----------------------------------------------------
        # 5. Ensure binary image
        # ----------------------------------------------------

        _, binary_img = cv2.threshold(
            binary_img,
            127,
            255,
            cv2.THRESH_BINARY
        )

        # ----------------------------------------------------
        # 6. Detect dots
        # ----------------------------------------------------

        detection = DotDetector.detect_dots(
            binary_img
        )

        # ----------------------------------------------------
        # 7. Analyze grid
        # ----------------------------------------------------

        grid_analysis = GridAnalyzer.analyze(
            detection["dots"]
        )

        # ----------------------------------------------------
        # 8. Debug output
        # ----------------------------------------------------

        print("=== GRID ANALYSIS DEBUG ===")

        print(
            "Dot count:",
            detection["dot_count"]
        )

        print(
            "Rows:",
            detection["rows"]
        )

        print(
            "Columns:",
            detection["columns"]
        )

        print(
            "Grid analysis:",
            grid_analysis
        )

        print("===========================")

        # ----------------------------------------------------
        # 9. Return result
        # ----------------------------------------------------

        return {
            "success": True,

            "image_width": (
                proc_result["processed_width"]
            ),

            "image_height": (
                proc_result["processed_height"]
            ),

            "dot_count": (
                detection["dot_count"]
            ),

            "dots": (
                detection["dots"]
            ),

            "grid": grid_analysis,

            "message": (
                "Grid analysis completed successfully."
            )
        }

    except HTTPException as http_err:
        raise http_err

    except Exception as err:

        print(
            f"Grid analysis error: {str(err)}"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Grid analysis error: {str(err)}"
            )
        )


# ------------------------------------------------------------
# Phase 5: Kolam Path Analysis
# ------------------------------------------------------------

@app.post("/api/analyze-path")
async def analyze_path(file: UploadFile = File(...)):
    """
    Analyze the reconstructed Kolam grid and detect
    actual stroke pixels plus candidate connections
    between neighboring dots.
    """

    # --------------------------------------------------------
    # 1. Validate content type
    # --------------------------------------------------------

    if file.content_type not in SUPPORTED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported file format. "
                "Supported formats are: PNG, JPG, JPEG. "
                f"Received: {file.content_type}"
            )
        )

    try:

        # ----------------------------------------------------
        # 2. Read uploaded image
        # ----------------------------------------------------

        contents = await file.read()

        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=(
                    "File is too large. "
                    "Maximum size is 10 MB."
                )
            )

        # ----------------------------------------------------
        # 3. Preprocess image
        # ----------------------------------------------------

        proc_result = ImageProcessor.process_image(
            contents
        )

        # ----------------------------------------------------
        # 4. Decode processed image
        # ----------------------------------------------------

        b64_str = (
            proc_result["processed_base64"]
            .split(",", 1)[1]
        )

        img_data = base64.b64decode(
            b64_str
        )

        nparr = np.frombuffer(
            img_data,
            np.uint8
        )

        binary_img = cv2.imdecode(
            nparr,
            cv2.IMREAD_GRAYSCALE
        )

        if binary_img is None:
            raise ValueError(
                "Failed to decode processed image."
            )

        # ----------------------------------------------------
        # 5. Ensure binary image
        # ----------------------------------------------------

        _, binary_img = cv2.threshold(
            binary_img,
            127,
            255,
            cv2.THRESH_BINARY
        )

        # ----------------------------------------------------
        # 6. Detect dots
        # ----------------------------------------------------

        detection = DotDetector.detect_dots(
            binary_img
        )

        # ----------------------------------------------------
        # 7. Reconstruct grid
        # ----------------------------------------------------

        grid_analysis = GridAnalyzer.analyze(
            detection["dots"]
        )

        # ----------------------------------------------------
        # 8. Detect actual Kolam stroke pixels
        # ----------------------------------------------------

        stroke_analysis = StrokeDetector.detect(
            binary_img,
            detection["dots"]
        )

        # ----------------------------------------------------
        # 9. Analyze candidate paths
        # ----------------------------------------------------

        path_analysis = KolamPathAnalyzer.analyze(
            grid_analysis,
	    stroke_analysis
        )

        # ----------------------------------------------------
        # 10. Debug
        # ----------------------------------------------------

        print("=== KOLAM PATH ANALYSIS DEBUG ===")

        print(
            "Nodes:",
            path_analysis["node_count"]
        )

        print(
            "Edges:",
            path_analysis["edge_count"]
        )

        print(
            "Horizontal edges:",
            path_analysis["horizontal_edges"]
        )

        print(
            "Diagonal edges:",
            path_analysis["diagonal_edges"]
        )

        print(
            "Stroke analysis:",
            stroke_analysis
        )

        print("=================================")

        # ----------------------------------------------------
        # 11. Return result
        # ----------------------------------------------------

        return {
            "success": True,

            "image_width": (
                proc_result["processed_width"]
            ),

            "image_height": (
                proc_result["processed_height"]
            ),

            "dot_count": (
                detection["dot_count"]
            ),

            "grid": grid_analysis,

            "stroke_analysis": stroke_analysis,

            "path_analysis": path_analysis,

            "message": (
                "Kolam path and stroke analysis "
                "completed successfully."
            )
        }

    except HTTPException as http_err:
        raise http_err

    except Exception as err:

        print(
            f"Kolam path analysis error: {str(err)}"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Kolam path analysis error: "
                f"{str(err)}"
            )
        )