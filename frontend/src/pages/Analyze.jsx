import React, { useState, useRef, useEffect } from 'react';
import { UploadCloud, Image as ImageIcon, Trash2, CheckCircle2, AlertTriangle, Play, Pause, Maximize2, Download, RefreshCw } from 'lucide-react';
import { analyzeKolamImage, detectKolamDots, traceKolamLines, analyzeKolamStructure } from '../services/api';

const tutorialStyles = `
@keyframes pulseRing {
  0% { transform: scale(0.95); opacity: 0.8; }
  50% { transform: scale(1.1); opacity: 0.4; }
  100% { transform: scale(0.95); opacity: 0.8; }
}
@keyframes pulseStroke {
  0% { stroke-width: 5; opacity: 0.7; }
  50% { stroke-width: 7; opacity: 1; }
  100% { stroke-width: 5; opacity: 0.7; }
}
.pulse-ring {
  animation: pulseRing 1.5s infinite ease-in-out;
  transform-origin: center;
}
.pulse-stroke {
  animation: pulseStroke 1.5s infinite ease-in-out;
}
`;

/**
 * Functional Analyze Page Component for Phase 2
 * @param {object} props
 * @param {function} props.setCurrentPage - Setter to change current visible page
 */
export default function Analyze({ setCurrentPage }) {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [dimensions, setDimensions] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const fileInputRef = useRef(null);

  // Revoke object URL on unmount to avoid memory leaks
  useEffect(() => {
    return () => {
      if (previewUrl && previewUrl.startsWith('blob:')) {
        URL.revokeObjectURL(previewUrl);
      }
    };
  }, [previewUrl]);

  // Handle Drag Over
  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  // Helper to load file and extract dimensions
  const loadFileDetails = (file) => {
    setError('');
    setResult(null);

    // Validate MIME type
    const validTypes = ['image/png', 'image/jpeg', 'image/jpg'];
    if (!validTypes.includes(file.type)) {
      setError('Unsupported file type. Please upload a PNG, JPG, or JPEG image.');
      return;
    }

    // Validate size (10 MB)
    const maxSize = 10 * 1024 * 1024;
    if (file.size > maxSize) {
      setError('File is too large. Maximum supported size is 10 MB.');
      return;
    }

    setSelectedFile(file);
    
    // Revoke previous URL if existing
    if (previewUrl && previewUrl.startsWith('blob:')) {
      URL.revokeObjectURL(previewUrl);
    }

    const localUrl = URL.createObjectURL(file);
    setPreviewUrl(localUrl);

    // Extract image dimensions using browser Image constructor
    const img = new Image();
    img.onload = () => {
      setDimensions({ width: img.width, height: img.height });
    };
    img.src = localUrl;
  };

  // Handle Drop
  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      loadFileDetails(e.dataTransfer.files[0]);
    }
  };

  // Handle File Input Change
  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      loadFileDetails(e.target.files[0]);
    }
  };

  // Handle click on drag zone to open file picker
  const onButtonClick = () => {
    fileInputRef.current.click();
  };

  // Reset all states
  const handleRemove = () => {
    setSelectedFile(null);
    if (previewUrl && previewUrl.startsWith('blob:')) {
      URL.revokeObjectURL(previewUrl);
    }
    setPreviewUrl('');
    setDimensions(null);
    setError('');
    setResult(null);
    setDetectError('');
    setDotData(null);
    setTraceError('');
    setTraceData(null);
    setStructureError('');
    setStructureData(null);
    setTutorialActive(false);
    setTutorialTime(-3.0);
    setPlaying(false);
    setSpeed(1.0);
    setAutoPlay(true);
    setPathLength(0);
    setFullscreenActive(false);
    setVideoDownloading(false);
    setVideoDownloadProgress(0);
  };

  // Trigger analysis upload
  const handleAnalyze = async () => {
    if (!selectedFile) return;

    try {
      setLoading(true);
      setError('');
      setDetectError('');
      setDotData(null);
      setTraceError('');
      setTraceData(null);
      setStructureError('');
      setStructureData(null);
      setTutorialActive(false);
      setTutorialTime(-3.0);
      setPlaying(false);
      setSpeed(1.0);
      setAutoPlay(true);
      setPathLength(0);
      setFullscreenActive(false);
      setVideoDownloading(false);
      setVideoDownloadProgress(0);

      const responseData = await analyzeKolamImage(selectedFile);
      if (responseData.success) {
        setResult(responseData);
      } else {
        setError(responseData.message || 'Image preprocessing failed.');
      }
    } catch (err) {
      setError(err.message || 'An error occurred connecting to the server. Make sure the FastAPI backend is running.');
    } finally {
      setLoading(false);
    }
  };

  // New state for dot detection
  const [detectLoading, setDetectLoading] = useState(false);
  const [detectError, setDetectError] = useState('');
  const [dotData, setDotData] = useState(null);

  // New state for line tracing
  const [traceLoading, setTraceLoading] = useState(false);
  const [traceError, setTraceError] = useState('');
  const [traceData, setTraceData] = useState(null);

  // New state for structural analysis
  const [structureLoading, setStructureLoading] = useState(false);
  const [structureError, setStructureError] = useState('');
  const [structureData, setStructureData] = useState(null);

  // New state for Step-by-Step Drawing Tutorial
  const [tutorialActive, setTutorialActive] = useState(false);
  const [tutorialTime, setTutorialTime] = useState(-3.0); // in seconds, starts at -3.0s for intro
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1.0);
  const [autoPlay, setAutoPlay] = useState(true);
  const [pathLength, setPathLength] = useState(0);
  const [fullscreenActive, setFullscreenActive] = useState(false);
  const [videoDownloading, setVideoDownloading] = useState(false);
  const [videoDownloadProgress, setVideoDownloadProgress] = useState(0);
  const [debugMode, setDebugMode] = useState(false);

  const currentPathRef = useRef(null);

  // Helper to generate a smooth cubic Bezier path passing exactly through coordinates
  const getCubicBezierPath = (points) => {
    if (!points || points.length < 2) return "";
    if (points.length === 2) {
      return `M ${points[0].x} ${points[0].y} L ${points[1].x} ${points[1].y}`;
    }
    
    let d = `M ${points[0].x} ${points[0].y}`;
    for (let i = 0; i < points.length - 1; i++) {
      const p = points[i];
      const next = points[i + 1];
      const prev = i > 0 ? points[i - 1] : p;
      const nextNext = i < points.length - 2 ? points[i + 2] : next;
      
      const cp1x = p.x + (next.x - prev.x) * 0.15;
      const cp1y = p.y + (next.y - prev.y) * 0.15;
      const cp2x = next.x - (nextNext.x - p.x) * 0.15;
      const cp2y = next.y - (nextNext.y - p.y) * 0.15;
      
      d += ` C ${cp1x} ${cp1y}, ${cp2x} ${cp2y}, ${next.x} ${next.y}`;
    }
    return d;
  };

  // Convert the sequence of graph dots in a stroke to actual offset Kolam drawing coordinates passing BETWEEN dots
  const getDrawingPoints = (stroke) => {
    if (!stroke || !stroke.path_points || stroke.path_points.length < 2) return [];
    
    // If it's a skeleton path, it already contains centerline stroke coordinates in pixel space. Use directly!
    if (!stroke.highlighted_edges || stroke.highlighted_edges.length === 0) {
      return stroke.path_points;
    }
    
    // Fallback: convert dot centers to midpoints
    const points = stroke.path_points;
    const drawPoints = [];
    
    const first = points[0];
    const last = points[points.length - 1];
    const isClosed = first.row === last.row && first.column === last.column;
    
    if (isClosed) {
      for (let i = 0; i < points.length - 1; i++) {
        const p0 = points[i];
        const p1 = points[i + 1];
        drawPoints.push({
          x: (p0.x + p1.x) / 2,
          y: (p0.y + p1.y) / 2
        });
      }
      if (drawPoints.length > 0) {
        drawPoints.push({ ...drawPoints[0] });
      }
    } else {
      for (let i = 0; i < points.length - 1; i++) {
        const p0 = points[i];
        const p1 = points[i + 1];
        drawPoints.push({
          x: (p0.x + p1.x) / 2,
          y: (p0.y + p1.y) / 2
        });
      }
      
      const pStart = points[0];
      const pStartNext = points[1];
      const dxStart = pStart.x - pStartNext.x;
      const dyStart = pStart.y - pStartNext.y;
      const lenStart = Math.sqrt(dxStart * dxStart + dyStart * dyStart);
      if (lenStart > 0) {
        drawPoints.unshift({
          x: pStart.x + (dxStart / lenStart) * 8,
          y: pStart.y + (dyStart / lenStart) * 8
        });
      }
      
      const pEnd = points[points.length - 1];
      const pEndPrev = points[points.length - 2];
      const dxEnd = pEnd.x - pEndPrev.x;
      const dyEnd = pEnd.y - pEndPrev.y;
      const lenEnd = Math.sqrt(dxEnd * dxEnd + dyEnd * dyEnd);
      if (lenEnd > 0) {
        drawPoints.push({
          x: pEnd.x + (dxEnd / lenEnd) * 8,
          y: pEnd.y + (dyEnd / lenEnd) * 8
        });
      }
    }
    return drawPoints;
  };

  // Helper to compute total duration of the entire drawing tutorial (3s intro + variable stroke draw times + pauses)
  const getTutorialTotalDuration = (tutorial) => {
    if (!tutorial) return 3.0;
    let dur = 3.0; // 3 seconds intro
    tutorial.forEach((stroke) => {
      const pts = stroke.path_points ? stroke.path_points.length : 2;
      dur += 0.8 + pts * 0.2 + 0.5; // draw duration + 0.5s pause
    });
    return dur;
  };

  // Helper to compute active stroke index and progress fraction (t) at any elapsed time
  const getPlaybackState = (time, tutorial) => {
    if (!tutorial || tutorial.length === 0) {
      return { currentStrokeIndex: 0, t: 0.0, isIntro: true };
    }
    if (time < 0) {
      return { currentStrokeIndex: 0, t: 0.0, isIntro: true };
    }
    
    let remainingTime = time;
    for (let i = 0; i < tutorial.length; i++) {
      const stroke = tutorial[i];
      const pts = stroke.path_points ? stroke.path_points.length : 2;
      const drawDuration = 0.8 + pts * 0.2;
      const pauseDuration = 0.5;
      const totalDuration = drawDuration + pauseDuration;
      
      if (remainingTime < totalDuration) {
        if (remainingTime < drawDuration) {
          return { currentStrokeIndex: i, t: remainingTime / drawDuration, isIntro: false };
        } else {
          return { currentStrokeIndex: i, t: 1.0, isIntro: false };
        }
      }
      remainingTime -= totalDuration;
    }
    return { currentStrokeIndex: tutorial.length, t: 1.0, isIntro: false };
  };

  // Fullscreen event listener
  useEffect(() => {
    const handleFullscreenChange = () => {
      setFullscreenActive(!!document.fullscreenElement);
    };
    document.addEventListener("fullscreenchange", handleFullscreenChange);
    return () => document.removeEventListener("fullscreenchange", handleFullscreenChange);
  }, []);

  const toggleFullscreen = () => {
    const elem = document.getElementById("tutorial-player-container");
    if (!elem) return;
    if (!document.fullscreenElement) {
      elem.requestFullscreen().then(() => setFullscreenActive(true)).catch(err => {
        console.warn("Fullscreen request failed", err);
      });
    } else {
      document.exitFullscreen();
      setFullscreenActive(false);
    }
  };

  const { currentStrokeIndex, t: currentT, isIntro } = getPlaybackState(tutorialTime, structureData?.tutorial);

  // Sync pathLength when stroke or progress changes
  useEffect(() => {
    if (currentPathRef.current) {
      try {
        setPathLength(currentPathRef.current.getTotalLength());
      } catch (e) {
        setPathLength(0);
      }
    }
  }, [currentStrokeIndex, tutorialActive, structureData]);

  // Animation Loop for Step-by-Step Drawing Tutorial
  useEffect(() => {
    if (!tutorialActive || !playing || !structureData || !structureData.tutorial) {
      return;
    }

    const totalDuration = getTutorialTotalDuration(structureData.tutorial);
    let lastTime = performance.now();
    let frameId;

    const loop = (now) => {
      const deltaMs = now - lastTime;
      lastTime = now;
      const deltaSec = deltaMs / 1000.0;

      setTutorialTime((prev) => {
        const next = prev + deltaSec * speed;
        const maxTime = totalDuration - 3.0;
        if (next >= maxTime) {
          setPlaying(false);
          return maxTime;
        }
        return next;
      });

      frameId = requestAnimationFrame(loop);
    };

    frameId = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(frameId);
  }, [tutorialActive, playing, speed, structureData]);

  // Download WebM Video of the Drawing Tutorial using Canvas + MediaRecorder
  const handleDownloadVideo = async () => {
    if (!structureData || !structureData.tutorial || !dotData) return;
    
    setVideoDownloading(true);
    setVideoDownloadProgress(0);
    
    try {
      const canvas = document.createElement("canvas");
      const width = dotData.image_width || 500;
      const height = dotData.image_height || 500;
      canvas.width = width;
      canvas.height = height;
      const ctx = canvas.getContext("2d");
      
      const stream = canvas.captureStream(30);
      const recorder = new MediaRecorder(stream, { mimeType: "video/webm;codecs=vp8" });
      const chunks = [];
      recorder.ondataavailable = (e) => {
        if (e.data && e.data.size > 0) chunks.push(e.data);
      };
      
      recorder.start();
      
      const totalDuration = getTutorialTotalDuration(structureData.tutorial);
      const fps = 30;
      const totalFrames = Math.ceil(totalDuration * fps);
      let currentFrame = 0;
      
      const renderFrame = (elapsedTime) => {
        // Pure black clean background
        ctx.fillStyle = "#000000";
        ctx.fillRect(0, 0, width, height);
        
        // 1. Draw static guide dots in the background
        dotData.dots.forEach((dot) => {
          ctx.fillStyle = "#ffffff";
          ctx.beginPath();
          ctx.arc(dot.x, dot.y, (dot.radius || 5) * 0.75, 0, 2 * Math.PI);
          ctx.fill();
        });
        
        const { currentStrokeIndex: frameIdx, t: frameT, isIntro: frameIntro } = getPlaybackState(elapsedTime, structureData.tutorial);
        
        ctx.lineCap = "round";
        ctx.lineJoin = "round";
        
        if (!frameIntro) {
          // Draw fully completed strokes in pure white
          for (let i = 0; i < frameIdx; i++) {
            const stroke = structureData.tutorial[i];
            const drawPts = getDrawingPoints(stroke);
            if (drawPts.length < 2) continue;
            
            const pathD = getCubicBezierPath(drawPts);
            const path2d = new Path2D(pathD);
            
            ctx.lineWidth = 8.0;
            ctx.strokeStyle = "#ffffff";
            ctx.stroke(path2d);
          }
          
          // Draw current stroke progressively in pure white
          if (frameIdx < structureData.tutorial.length) {
            const stroke = structureData.tutorial[frameIdx];
            const drawPts = getDrawingPoints(stroke);
            if (drawPts.length >= 2 && frameT > 0) {
              const pathD = getCubicBezierPath(drawPts);
              const path2d = new Path2D(pathD);
              
              const tempPath = document.createElementNS('http://www.w3.org/2000/svg', 'path');
              tempPath.setAttribute('d', pathD);
              const length = tempPath.getTotalLength();
              
              ctx.save();
              ctx.lineWidth = 8.0;
              ctx.strokeStyle = "#ffffff";
              ctx.setLineDash([length, length]);
              ctx.lineDashOffset = length * (1.0 - frameT);
              ctx.stroke(path2d);
              ctx.restore();
              
              // Pen tip cursor
              const pt = tempPath.getPointAtLength(frameT * length);
              ctx.shadowBlur = 6;
              ctx.shadowColor = "#ec4899";
              ctx.fillStyle = "#ec4899";
              ctx.strokeStyle = "#ffffff";
              ctx.lineWidth = 1.5;
              ctx.beginPath();
              ctx.arc(pt.x, pt.y, 5, 0, 2 * Math.PI);
              ctx.fill();
              ctx.stroke();
              ctx.shadowBlur = 0;
            }
          }
        }
      };
      
      const encodeLoop = () => {
        if (currentFrame >= totalFrames) {
          recorder.stop();
          recorder.onstop = () => {
            const blob = new Blob(chunks, { type: "video/webm" });
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `kolam_drawing_tutorial.webm`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            setVideoDownloading(false);
          };
          return;
        }
        
        const elapsedTime = -3.0 + (currentFrame / totalFrames) * totalDuration;
        renderFrame(elapsedTime);
        setVideoDownloadProgress(Math.round((currentFrame / totalFrames) * 100));
        currentFrame++;
        
        setTimeout(encodeLoop, 0);
      };
      
      encodeLoop();
    } catch (e) {
      console.error(e);
      alert("Failed to export tutorial video: " + e.message);
      setVideoDownloading(false);
    }
  };

  // Trigger dot detection after preprocessing
  const handleDetectDots = async () => {
    if (!selectedFile) return;
    try {
      setDetectLoading(true);
      setDetectError('');
      const detectionResult = await detectKolamDots(selectedFile);
      if (detectionResult.success) {
        setDotData(detectionResult);
      } else {
        setDetectError(detectionResult.message || 'Dot detection failed.');
      }
    } catch (err) {
      setDetectError(err.message || 'Error connecting to dot detection endpoint.');
    } finally {
      setDetectLoading(false);
    }
  };

  // Trigger line tracing after dot detection
  const handleTraceLines = async () => {
    if (!selectedFile) return;
    try {
      setTraceLoading(true);
      setTraceError('');
      const tracingResult = await traceKolamLines(selectedFile);
      if (tracingResult.success) {
        setTraceData(tracingResult);
      } else {
        setTraceError(tracingResult.message || 'Line tracing failed.');
      }
    } catch (err) {
      setTraceError(err.message || 'Error connecting to line tracing endpoint.');
    } finally {
      setTraceLoading(false);
    }
  };

  // Trigger structural, geometric, and symmetry analysis after tracing
  const handleAnalyzeStructure = async () => {
    if (!selectedFile) return;
    try {
      setStructureLoading(true);
      setStructureError('');
      const structureResult = await analyzeKolamStructure(selectedFile);
      if (structureResult.success) {
        setStructureData(structureResult);
        // Sync dots and edges state so they are rendered in the overlay
        setDotData({
          dots: structureResult.nodes,
          image_width: structureResult.image_width,
          image_height: structureResult.image_height,
          dot_count: structureResult.grid.dot_count,
          rows: structureResult.grid.rows,
          columns: structureResult.grid.columns,
          avg_spacing: structureResult.grid.average_spacing
        });
        setTraceData({
          edges: structureResult.edges,
          nodes: structureResult.nodes,
          edge_count: structureResult.graph.edges,
          node_count: structureResult.graph.nodes
        });
      } else {
        setStructureError(structureResult.message || 'Structural analysis failed.');
      }
    } catch (err) {
      setStructureError(err.message || 'Error connecting to structural analysis endpoint.');
    } finally {
      setStructureLoading(false);
    }
  };

  return (
    <div className="container">
      <style>{tutorialStyles}</style>
      <div className="upload-wrapper">
        <h2 className="upload-title">Kolam Analysis</h2>
        <p className="upload-subtitle">
          Upload a photo of a traditional Kolam. The system will preprocess it to extract clean strokes for later symmetry and dot identification.
        </p>

        {/* Error Banner */}
        {error && (
          <div className="error-banner">
            <AlertTriangle size={20} />
            <span>{error}</span>
          </div>
        )}

        {/* 1. Drag & Drop Upload Zone */}
        {!selectedFile && !loading && !result && (
          <div 
            className={`upload-zone ${dragActive ? 'drag-active' : ''}`}
            onDragEnter={handleDrag}
            onDragOver={handleDrag}
            onDragLeave={handleDrag}
            onDrop={handleDrop}
            onClick={onButtonClick}
          >
            <input 
              ref={fileInputRef}
              type="file" 
              className="file-input" 
              accept=".png, .jpg, .jpeg"
              onChange={handleFileChange}
            />
            <div className="feature-icon-wrapper upload-icon">
              <UploadCloud size={32} />
            </div>
            <div className="upload-instructions">
              <h4>Drag and drop your Kolam image here</h4>
              <p>Supports PNG, JPG, or JPEG (Max 10 MB)</p>
            </div>
            <button type="button" className="btn btn-secondary" style={{ width: 'auto' }}>
              Select File
            </button>
          </div>
        )}

        {/* 2. File Selected Preview & Controls */}
        {selectedFile && !loading && !result && (
          <div className="preview-container">
            <div className="preview-card">
              <div className="preview-thumbnail-wrapper">
                <img 
                  src={previewUrl} 
                  alt="Kolam Upload Preview" 
                  className="preview-thumbnail"
                />
              </div>
              <div className="preview-details">
                <h3 className="file-name">{selectedFile.name}</h3>
                <div className="file-meta-grid">
                  <span className="meta-badge">
                    {(selectedFile.size / 1024).toFixed(1)} KB
                  </span>
                  {dimensions && (
                    <span className="meta-badge">
                      {dimensions.width} × {dimensions.height} px
                    </span>
                  )}
                  <span className="meta-badge orange">
                    Ready to preprocess
                  </span>
                </div>
              </div>
            </div>

            <div className="preview-actions">
              <button 
                type="button" 
                className="btn btn-text"
                onClick={handleRemove}
              >
                <Trash2 size={16} /> Remove File
              </button>
              
              <button 
                type="button" 
                className="btn btn-primary"
                onClick={handleAnalyze}
                style={{ width: 'auto' }}
              >
                Analyze Kolam <Play size={16} />
              </button>
            </div>
          </div>
        )}

        {/* 3. Loading State Spinner */}
        {loading && (
          <div className="loading-wrapper">
            <div className="spinner" />
            <h3>Preprocessing Image...</h3>
            <p className="upload-subtitle" style={{ marginBottom: 0 }}>
              Applying grayscale conversion, noise reduction, and smart background adaptive thresholding.
            </p>
          </div>
        )}

        {/* 4. Preprocessed Side-by-Side Results */}
        {result && (
          <div className="analysis-results-wrapper">
            <div className="results-header-info">
              <h3>Preprocessing Results</h3>
              <div className="file-meta-grid">
                <span className="meta-badge">
                  Format: {result.original.format.split('/')[1].toUpperCase()}
                </span>
                <span className="meta-badge">
                  Background Detected: {result.preprocessing.background_type.toUpperCase()}
                </span>
              </div>
            </div>

            <div className="results-grid">
              {/* Left Panel: Original Image */}
              <div className="result-panel">
                <h4>Original Image</h4>
                <div className="result-image-box">
                  <img src={previewUrl} alt="Original uploaded Kolam" />
                </div>
                <div className="file-meta-grid" style={{ justifyContent: 'center' }}>
                  <span className="meta-badge">
                    {result.original.width} × {result.original.height} px
                  </span>
                </div>
              </div>

              {/* Right Panel: Preprocessed Binary Image with Dot & Path Overlay */}
              <div className="result-panel">
                <h4>Preprocessed Strokes {dotData && "with Overlay"}</h4>
                <div className="result-image-box" style={tutorialActive ? { backgroundColor: '#000000', borderColor: '#1e293b' } : {}}>
                  <div style={{ 
                    position: 'relative', 
                    display: 'inline-block', 
                    maxWidth: '100%', 
                    maxHeight: '100%',
                    backgroundColor: tutorialActive ? '#000000' : 'transparent'
                  }}>
                    <img 
                      src={result.processed_image} 
                      alt="Preprocessed thresholded Kolam" 
                      style={{ 
                        display: 'block', 
                        maxWidth: '100%', 
                        maxHeight: '100%', 
                        objectFit: 'contain',
                        opacity: tutorialActive ? (debugMode ? 0.18 : 0.0) : 1.0,
                        transition: 'opacity 0.2s ease'
                      }}
                    />
                    {dotData && (
                      <svg 
                        className="dot-overlay" 
                        viewBox={`0 0 ${dotData.image_width || result.preprocessing.width} ${dotData.image_height || result.preprocessing.height}`}
                        style={{
                          position: 'absolute',
                          top: 0,
                          left: 0,
                          width: '100%',
                          height: '100%',
                          pointerEvents: 'none'
                        }}
                      >
                        {/* 1. Show all guide dots immediately in the background */}
                        {tutorialActive && dotData.dots.map((dot, idx) => (
                          <circle 
                            key={`bg-dot-${idx}`}
                            cx={dot.x} 
                            cy={dot.y} 
                            r={dot.radius ? dot.radius * 0.75 : 4.0} 
                            fill="#ffffff" 
                            opacity={0.9}
                          />
                        ))}

                        {/* 2. Draw tutorial strokes or normal connections */}
                        {tutorialActive && structureData && structureData.tutorial ? (
                          <>
                            {/* If debugMode is active, draw all generated tutorial curves in cyan in the background */}
                            {debugMode && structureData.tutorial.map((stroke, idx) => {
                              const drawPts = getDrawingPoints(stroke);
                              if (drawPts.length < 2) return null;
                              return (
                                <path 
                                  key={`debug-stroke-${idx}`}
                                  d={getCubicBezierPath(drawPts)}
                                  stroke="#00ffff" // Cyan
                                  strokeWidth="2"
                                  fill="none"
                                  opacity={0.6}
                                />
                              );
                            })}

                            {/* If debugMode is active, draw all detected dots in red */}
                            {debugMode && structureData.nodes && structureData.nodes.map((node, idx) => {
                              // Match original dot radius
                              const origDot = dotData.dots.find(d => Math.abs(d.x - node.x) < 2.0 && Math.abs(d.y - node.y) < 2.0);
                              const r = origDot ? (origDot.radius || 6.0) : 6.0;
                              return (
                                <circle 
                                  key={`debug-node-${idx}`}
                                  cx={node.x}
                                  cy={node.y}
                                  r={r}
                                  stroke="#ff0000" // Red
                                  strokeWidth="1.5"
                                  fill="none"
                                  opacity={0.8}
                                />
                              );
                            })}

                            {/* Draw all completed strokes in pure white */}
                            {!isIntro && structureData.tutorial.slice(0, currentStrokeIndex).map((stroke, idx) => {
                              const drawPts = getDrawingPoints(stroke);
                              if (drawPts.length < 2) return null;
                              return (
                                <path 
                                  key={`completed-${idx}`}
                                  d={getCubicBezierPath(drawPts)}
                                  stroke="#ffffff" // Pure White
                                  strokeWidth="8.0" // Thicker stroke matching the original Kolam
                                  strokeLinecap="round"
                                  strokeLinejoin="round"
                                  fill="none"
                                  opacity={1.0}
                                />
                              );
                            })}

                            {/* Draw currently highlighted stroke progressively in pure white */}
                            {(() => {
                              if (isIntro) return null;
                              const stroke = structureData.tutorial[currentStrokeIndex];
                              if (!stroke) return null;
                              const drawPts = getDrawingPoints(stroke);
                              if (drawPts.length < 2) return null;
                              
                              const pathD = getCubicBezierPath(drawPts);
                              
                              // Calculate cursor coordinates on current path
                              let cursorPoint = null;
                              if (currentPathRef.current && pathLength > 0) {
                                try {
                                  cursorPoint = currentPathRef.current.getPointAtLength(currentT * pathLength);
                                } catch (e) {
                                  // Fallback
                                }
                              }
                              
                              return (
                                <g key="progressive-group">
                                  {/* Active progressive stroke in pure white */}
                                  <path 
                                    ref={currentPathRef}
                                    d={pathD}
                                    stroke="#ffffff" // Pure White
                                    strokeWidth="8.0" // Thicker stroke matching the original Kolam
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    fill="none"
                                    opacity={1.0}
                                    strokeDasharray={pathLength || 1000}
                                    strokeDashoffset={(pathLength || 1000) * (1.0 - currentT)}
                                  />
                                  {cursorPoint && (
                                    <>
                                      {/* Glowing Contrasting Pen Cursor Tip */}
                                      <circle 
                                        cx={cursorPoint.x} 
                                        cy={cursorPoint.y} 
                                        r="5" 
                                        fill="#ec4899" // Contrast pink pen-tip
                                        stroke="#ffffff" 
                                        strokeWidth="1.5"
                                        style={{ filter: 'drop-shadow(0 0 3px #ec4899)' }}
                                      />
                                      {/* Debug large green target circle over current pen tip */}
                                      {debugMode && (
                                        <circle 
                                          cx={cursorPoint.x} 
                                          cy={cursorPoint.y} 
                                          r="8" 
                                          fill="none" 
                                          stroke="#00ff00" // Green
                                          strokeWidth="2"
                                          opacity={0.9}
                                        />
                                      )}
                                    </>
                                  )}
                                </g>
                              );
                            })()}
                          </>
                        ) : (
                          /* Draw normal connections (lines) and axes only in debugMode */
                          <>
                            {debugMode && traceData && traceData.edges && traceData.edges.map((edge, idx) => {
                              const nodesSource = traceData.nodes || [];
                              const fromNode = nodesSource.find(n => n.row === edge.from.row && n.column === edge.from.column);
                              const toNode = nodesSource.find(n => n.row === edge.to.row && n.column === edge.to.column);
                              if (!fromNode || !toNode) return null;
                              
                              let strokeColor = "#06b6d4"; // Cyan for horizontal/vertical
                              if (edge.type === "diagonal") {
                                strokeColor = "#3b82f6"; // Blue for diagonal
                              }
                              
                              return (
                                <line 
                                  key={idx}
                                  x1={fromNode.x}
                                  y1={fromNode.y}
                                  x2={toNode.x}
                                  y2={toNode.y}
                                  stroke={strokeColor}
                                  strokeWidth="3.5"
                                  strokeLinecap="round"
                                  opacity={0.85}
                                />
                              );
                            })}
                            
                            {debugMode && structureData && structureData.geometry && (
                              <>
                                {structureData.symmetry.vertical.detected && (
                                  <line 
                                    x1={structureData.geometry.center.x}
                                    y1={structureData.geometry.bounding_box.y_min - 10}
                                    x2={structureData.geometry.center.x}
                                    y2={structureData.geometry.bounding_box.y_max + 10}
                                    stroke="#eab308"
                                    strokeWidth="2.5"
                                    strokeDasharray="6,4"
                                    opacity={0.8}
                                  />
                                )}
                                
                                {structureData.symmetry.horizontal.detected && (
                                  <line 
                                    x1={structureData.geometry.bounding_box.x_min - 10}
                                    y1={structureData.geometry.center.y}
                                    x2={structureData.geometry.bounding_box.x_max + 10}
                                    y2={structureData.geometry.center.y}
                                    stroke="#eab308"
                                    strokeWidth="2.5"
                                    strokeDasharray="6,4"
                                    opacity={0.8}
                                  />
                                )}
                                
                                <circle 
                                  cx={structureData.geometry.center.x}
                                  cy={structureData.geometry.center.y}
                                  r="8"
                                  fill="none"
                                  stroke="#eab308"
                                  strokeWidth="1.5"
                                  opacity={0.9}
                                />
                                <circle 
                                  cx={structureData.geometry.center.x}
                                  cy={structureData.geometry.center.y}
                                  r="2.5"
                                  fill="#eab308"
                                  opacity={0.9}
                                />
                              </>
                            )}
                          </>
                        )}
                        
                        {/* 3. Draw dot circles on top of lines */}
                        {dotData.dots.map((dot, idx) => {
                          if (tutorialActive || !debugMode) {
                            return null;
                          }
                          
                          const isHighlighted = tutorialActive && tutorialProgress >= 0 && structureData && structureData.tutorial && (() => {
                            const stroke = structureData.tutorial[currentStrokeIndex];
                            if (!stroke) return false;
                            return stroke.highlighted_nodes.some(hn => hn.row === dot.row && hn.column === dot.column);
                          })();
                          
                          return (
                            <g key={idx}>
                              {isHighlighted && (
                                <circle 
                                  cx={dot.x} 
                                  cy={dot.y} 
                                  r={(dot.radius || 6) + 6} 
                                  fill="none" 
                                  stroke="#ec4899"
                                  strokeWidth="2"
                                  opacity={0.8}
                                  className="pulse-ring"
                                />
                              )}
                              <circle 
                                cx={dot.x} 
                                cy={dot.y} 
                                r={dot.radius || 6} 
                                fill={isHighlighted ? "#ec4899" : "var(--primary-orange, #e07a5f)"} 
                                stroke="#fff"
                                strokeWidth="1.5"
                                opacity={0.85} 
                              />
                            </g>
                          );
                        })}
                      </svg>
                    )}
                  </div>
                </div>
                <div className="file-meta-grid" style={{ justifyContent: 'center' }}>
                  <span className="meta-badge orange">
                    {result.preprocessing.width} × {result.preprocessing.height} px
                  </span>
                  {dotData && (
                    <span className="meta-badge">
                      Dots: {dotData.dot_count}
                    </span>
                  )}
                  {traceData && (
                    <span className="meta-badge">
                      Edges: {traceData.edge_count}
                    </span>
                  )}
                </div>
              </div>
            </div>

            {/* Processing Status Notification */}
            <div className="conn-alert connected" style={{ margin: '16px 0 0 0', maxWidth: 'none' }}>
              <CheckCircle2 size={20} />
              <div>
                <strong>Status:</strong> {result.message || 'Image successfully uploaded and preprocessed.'}
              </div>
            </div>

            {/* Dot Detection Section */}
            {(!detectLoading && !dotData) && (
              <div className="placeholder-analysis-status" style={{ backgroundColor: 'var(--cream-darker)', border: '1px dashed var(--border-color)', marginTop: '24px' }}>
                <h5>Step 2: Dot & Grid Structure Detection</h5>
                <p>
                  Identify the pulli (dots) and grid spacing to reconstruct the Kolam's underlying geometry.
                </p>
                <button 
                  className="btn btn-primary" 
                  onClick={handleDetectDots} 
                  style={{ width: 'auto', marginTop: '12px' }}
                >
                  <Play size={16} style={{ marginRight: '8px' }} /> Run Dot Detection
                </button>
              </div>
            )}
            
            {detectLoading && (
              <div className="loading-wrapper" style={{ marginTop: '24px' }}>
                <div className="spinner" />
                <h3>Detecting Kolam Dots...</h3>
                <p className="upload-subtitle" style={{ marginBottom: 0 }}>
                  Analyzing circular contours and computing optimal dot spacing using grid fitting.
                </p>
              </div>
            )}
            
            {detectError && (
              <div className="error-banner" style={{ marginTop: '16px' }}>
                <AlertTriangle size={20} />
                <span>{detectError}</span>
              </div>
            )}
            
            {dotData && !traceLoading && !traceData && (
              <div className="placeholder-analysis-status" style={{ backgroundColor: 'rgba(224, 122, 95, 0.05)', border: '1px dashed var(--primary-orange)', marginTop: '24px' }}>
                <h5 style={{ color: 'var(--primary-orange)' }}>Grid Analysis Complete</h5>
                <div className="file-meta-grid" style={{ justifyContent: 'center', marginTop: '8px', gap: '16px' }}>
                  <span className="meta-badge" style={{ backgroundColor: 'rgba(224, 122, 95, 0.1)', color: 'var(--primary-orange)' }}>
                    Total Dots: {dotData.dot_count}
                  </span>
                  <span className="meta-badge" style={{ backgroundColor: 'rgba(224, 122, 95, 0.1)', color: 'var(--primary-orange)' }}>
                    Grid Dimensions: {dotData.rows} × {dotData.columns}
                  </span>
                  {dotData.avg_spacing && (
                    <span className="meta-badge" style={{ backgroundColor: 'rgba(224, 122, 95, 0.1)', color: 'var(--primary-orange)' }}>
                      Avg Spacing: {dotData.avg_spacing} px
                    </span>
                  )}
                </div>
                <p style={{ marginTop: '12px', fontSize: '13px' }}>
                  The dot coordinates have been successfully extracted and aligned to an approximate grid. The markers indicate the detected pulli overlaying the preprocessed image.
                </p>
                <div style={{ marginTop: '16px', borderTop: '1px dashed rgba(224, 122, 95, 0.2)', paddingTop: '16px', width: '100%' }}>
                  <h5 style={{ fontSize: '15px' }}>Step 3: Kolam Line / Stroke Tracing</h5>
                  <p style={{ fontSize: '13px', marginBottom: '12px' }}>
                    Detect the actual paths and connections between adjacent pulli based on stroke intensity evidence.
                  </p>
                  <button 
                    className="btn btn-primary" 
                    onClick={handleTraceLines} 
                    style={{ width: 'auto' }}
                  >
                    <Play size={16} style={{ marginRight: '8px' }} /> Trace Kolam Lines
                  </button>
                </div>
              </div>
            )}

            {traceLoading && (
              <div className="loading-wrapper" style={{ marginTop: '24px' }}>
                <div className="spinner" />
                <h3>Tracing Stroke Connections...</h3>
                <p className="upload-subtitle" style={{ marginBottom: 0 }}>
                  Analyzing pixel intensities and checking connectivity support between adjacent nodes.
                </p>
              </div>
            )}
            
            {traceError && (
              <div className="error-banner" style={{ marginTop: '16px' }}>
                <AlertTriangle size={20} />
                <span>{traceError}</span>
              </div>
            )}
            
            {traceData && !structureLoading && !structureData && (
              <div className="placeholder-analysis-status" style={{ backgroundColor: 'rgba(6, 182, 212, 0.05)', border: '1px solid rgba(6, 182, 212, 0.2)', marginTop: '24px' }}>
                <h5 style={{ color: '#06b6d4' }}>Line Tracing Complete</h5>
                <div className="file-meta-grid" style={{ justifyContent: 'center', marginTop: '8px', gap: '16px' }}>
                  <span className="meta-badge" style={{ backgroundColor: 'rgba(6, 182, 212, 0.1)', color: '#06b6d4' }}>
                    Nodes: {traceData.node_count}
                  </span>
                  <span className="meta-badge" style={{ backgroundColor: 'rgba(6, 182, 212, 0.1)', color: '#06b6d4' }}>
                    Connections: {traceData.edge_count}
                  </span>
                </div>
                <p style={{ marginTop: '12px', fontSize: '13px' }}>
                  Active stroke paths have been successfully traced. The markers indicate the detected pulli overlaying the preprocessed image.
                </p>
                <div style={{ marginTop: '16px', borderTop: '1px dashed rgba(6, 182, 212, 0.2)', paddingTop: '16px', width: '100%' }}>
                  <h5 style={{ fontSize: '15px', color: '#06b6d4' }}>Step 4: Symmetry & Structural Analysis</h5>
                  <p style={{ fontSize: '13px', marginBottom: '12px', color: 'var(--text-muted)' }}>
                    Analyze the grid geometry, center point, and horizontal/vertical/rotational symmetries of the traced graph.
                  </p>
                  <button 
                    className="btn btn-primary" 
                    onClick={handleAnalyzeStructure} 
                    style={{ width: 'auto', backgroundColor: '#06b6d4', borderColor: '#06b6d4' }}
                  >
                    <Play size={16} style={{ marginRight: '8px' }} /> Analyze Kolam Structure
                  </button>
                </div>
              </div>
            )}

            {structureLoading && (
              <div className="loading-wrapper" style={{ marginTop: '24px' }}>
                <div className="spinner" />
                <h3>Analyzing Grid & Symmetry...</h3>
                <p className="upload-subtitle" style={{ marginBottom: 0 }}>
                  Computing horizontal, vertical, and rotational reflection models for nodes and edges.
                </p>
              </div>
            )}
            
            {structureError && (
              <div className="error-banner" style={{ marginTop: '16px' }}>
                <AlertTriangle size={20} />
                <span>{structureError}</span>
              </div>
            )}
            
            {structureData && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', marginTop: '24px' }}>
                <div className="placeholder-analysis-status" style={{ backgroundColor: 'rgba(234, 179, 8, 0.05)', border: '1px solid rgba(234, 179, 8, 0.2)', marginTop: 0 }}>
                  <h5 style={{ color: '#eab308' }}>Symmetry & Structure Analysis Complete</h5>
                  
                  <div className="file-meta-grid" style={{ justifyContent: 'center', marginTop: '8px', gap: '16px' }}>
                    <span className="meta-badge" style={{ backgroundColor: 'rgba(234, 179, 8, 0.1)', color: '#eab308' }}>
                      Grid: {structureData.grid.rows} × {structureData.grid.columns} ({structureData.grid.dot_count} dots)
                    </span>
                    <span className="meta-badge" style={{ backgroundColor: 'rgba(234, 179, 8, 0.1)', color: '#eab308' }}>
                      Center: ({structureData.geometry.center.x.toFixed(0)}, {structureData.geometry.center.y.toFixed(0)})
                    </span>
                    <span className="meta-badge" style={{ backgroundColor: 'rgba(234, 179, 8, 0.1)', color: '#eab308' }}>
                      Spacing: {structureData.grid.average_spacing} px
                    </span>
                  </div>

                  <div style={{ marginTop: '16px', display: 'flex', flexDirection: 'column', gap: '8px', width: '100%', maxWidth: '400px', margin: '16px auto 0 auto', textAlign: 'left' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', borderBottom: '1px solid rgba(234, 179, 8, 0.1)', paddingBottom: '4px' }}>
                      <span>Horizontal Symmetry:</span>
                      <strong style={{ color: structureData.symmetry.horizontal.detected ? '#10b981' : '#ef4444' }}>
                        {structureData.symmetry.horizontal.detected ? 'Detected' : 'Not Detected'} ({(structureData.symmetry.horizontal.score * 100).toFixed(0)}%)
                      </strong>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', borderBottom: '1px solid rgba(234, 179, 8, 0.1)', paddingBottom: '4px' }}>
                      <span>Vertical Symmetry:</span>
                      <strong style={{ color: structureData.symmetry.vertical.detected ? '#10b981' : '#ef4444' }}>
                        {structureData.symmetry.vertical.detected ? 'Detected' : 'Not Detected'} ({(structureData.symmetry.vertical.score * 100).toFixed(0)}%)
                      </strong>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', borderBottom: '1px solid rgba(234, 179, 8, 0.1)', paddingBottom: '4px' }}>
                      <span>Rotational Symmetry:</span>
                      <strong style={{ color: structureData.symmetry.rotational.detected ? '#10b981' : '#ef4444' }}>
                        {structureData.symmetry.rotational.detected ? 'Detected' : 'Not Detected'} ({(structureData.symmetry.rotational.score * 100).toFixed(0)}%)
                      </strong>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', fontWeight: 'bold', paddingTop: '4px' }}>
                      <span>Overall Assessment:</span>
                      <span style={{ color: '#eab308', textTransform: 'uppercase', fontSize: '12px' }}>
                        {structureData.symmetry.assessment} ({(structureData.symmetry.overall_score * 100).toFixed(0)}%)
                      </span>
                    </div>
                  </div>

                  <p style={{ marginTop: '16px', fontSize: '13px' }}>
                    The symmetry axes are overlaid in dashed gold, and the center point is shown with a gold crosshair circle. Traced connections are color-coded (cyan for horizontal/vertical, blue for diagonal).
                  </p>
                </div>

                {/* Learn to Draw This Kolam Visual Step-by-Step Drawing Tutorial Controller */}
                {structureData.tutorial && structureData.tutorial.length > 0 && (
                  <div 
                    id="tutorial-player-container"
                    className="placeholder-analysis-status" 
                    style={fullscreenActive ? {
                      position: 'fixed',
                      top: 0,
                      left: 0,
                      width: '100vw',
                      height: '100vh',
                      backgroundColor: '#121214',
                      zIndex: 9999,
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'center',
                      justifyContent: 'center',
                      padding: '40px',
                      overflowY: 'auto',
                      border: 'none',
                      margin: 0
                    } : {
                      backgroundColor: 'rgba(236, 72, 153, 0.05)',
                      border: '1px solid rgba(236, 72, 153, 0.2)',
                      marginTop: 0,
                      width: '100%'
                    }}
                  >
                    {/* Video Downloading Modal Overlay */}
                    {videoDownloading && (
                      <div style={{ position: 'fixed', top: 0, left: 0, width: '100vw', height: '100vh', backgroundColor: 'rgba(0,0,0,0.85)', zIndex: 10000, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
                        <div className="spinner" style={{ borderColor: '#ec4899', borderTopColor: 'transparent', width: '50px', height: '50px' }} />
                        <h3 style={{ color: '#ec4899', marginTop: '20px' }}>Generating Video Tutorial...</h3>
                        <p style={{ color: 'var(--text-muted)' }}>Capturing canvas frames and encoding WebM stream: {videoDownloadProgress}%</p>
                      </div>
                    )}

                    <h5 style={{ color: '#ec4899', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px', fontSize: fullscreenActive ? '20px' : '15px', marginBottom: '16px' }}>
                      <Play size={fullscreenActive ? 22 : 18} /> KOLAM DRAWING TUTORIAL
                    </h5>
                    
                    {!tutorialActive ? (
                      <div style={{ marginTop: '12px' }}>
                        <p style={{ fontSize: '13px', marginBottom: '16px', color: 'var(--text-muted)' }}>
                          Click the button below to start an interactive visual drawing tutorial simulating how to draw this Kolam step-by-step.
                        </p>
                        <button 
                          className="btn btn-primary" 
                          onClick={() => { setTutorialActive(true); setTutorialTime(-3.0); setPlaying(true); }}
                          style={{ width: 'auto', backgroundColor: '#ec4899', borderColor: '#ec4899' }}
                        >
                          Start Tutorial ({structureData.tutorial.length} Strokes)
                        </button>
                      </div>
                    ) : (
                      <div style={{ width: '100%', maxWidth: fullscreenActive ? '800px' : 'none', marginTop: '12px' }}>
                        {/* Video Player Card */}
                        <div style={{ padding: '16px', backgroundColor: 'rgba(255, 255, 255, 0.05)', borderRadius: '6px', border: '1px solid rgba(236, 72, 153, 0.15)', textAlign: 'center', marginBottom: '16px' }}>
                          
                          {/* Top Heading Status info */}
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '12px', color: 'var(--text-muted)', marginBottom: '8px' }}>
                            <span>
                              {isIntro ? "INTRO: PLACING THE PULLI / DOT GRID" : `STROKE ${currentStrokeIndex + 1} OF ${structureData.tutorial.length}`}
                            </span>
                            <span style={{ fontWeight: 'bold', color: '#ec4899' }}>
                              {isIntro ? "Intro Phase" : (currentT >= 0.99 ? "Paused between strokes" : "Drawing...")}
                            </span>
                          </div>

                          {/* Draggable Progress Bar / Timeline seeking */}
                          {(() => {
                            const totalDurationSec = getTutorialTotalDuration(structureData.tutorial);
                            const maxVal = totalDurationSec - 3.0;
                            return (
                              <div style={{ display: 'flex', alignItems: 'center', gap: '10px', margin: '12px 0' }}>
                                <input 
                                  type="range"
                                  min={-3.0}
                                  max={maxVal}
                                  step={0.01}
                                  value={tutorialTime}
                                  onChange={(e) => {
                                    setPlaying(false);
                                    setTutorialTime(parseFloat(e.target.value));
                                  }}
                                  style={{
                                    flex: 1,
                                    cursor: 'pointer',
                                    accentColor: '#ec4899',
                                    height: '6px',
                                    borderRadius: '3px',
                                    outline: 'none'
                                  }}
                                />
                              </div>
                            );
                          })()}

                          {/* Time Clock Tracker */}
                          {(() => {
                            const totalDurationSec = getTutorialTotalDuration(structureData.tutorial);
                            const currentSec = Math.min(tutorialTime + 3.0, totalDurationSec);

                            const formatTime = (sec) => {
                              const m = Math.floor(sec / 60);
                              const s = Math.floor(sec % 60);
                              return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
                            };

                            return (
                              <div style={{ fontSize: '11px', color: 'var(--text-muted)', textAlign: 'right', marginTop: '-4px', marginBottom: '8px' }}>
                                {formatTime(currentSec)} / {formatTime(totalDurationSec)}
                              </div>
                            );
                          })()}

                          {/* Caption Instruction text */}
                          <p style={{ fontSize: '14px', margin: '8px 0', fontWeight: 'bold', color: 'var(--text-color)' }}>
                            {isIntro ? "Place the Dot Grid first before drawing starts." : (currentStrokeIndex === structureData.tutorial.length - 1 && currentT >= 0.99 ? "🎉 Kolam Complete! Excellent Job!" : `Drawing Stroke ${currentStrokeIndex + 1}`)}
                          </p>
                          <p style={{ fontSize: '12px', color: 'var(--text-muted)', margin: '0 0 16px 0', minHeight: '18px' }}>
                            {isIntro ? "Only place dots. Preparing coordinates..." : structureData.tutorial[currentStrokeIndex]?.instruction}
                          </p>

                          {/* Video-like Play/Pause/Prev/Next Controls */}
                          {(() => {
                            const jumpToStroke = (targetIdx) => {
                              setPlaying(false);
                              if (targetIdx < 0) {
                                setTutorialTime(-3.0);
                                return;
                              }
                              if (targetIdx >= structureData.tutorial.length) {
                                const totalDur = getTutorialTotalDuration(structureData.tutorial);
                                setTutorialTime(totalDur - 3.0);
                                return;
                              }
                              let targetTime = 0;
                              for (let i = 0; i < targetIdx; i++) {
                                const stroke = structureData.tutorial[i];
                                const pts = stroke.path_points ? stroke.path_points.length : 2;
                                targetTime += 0.8 + pts * 0.2 + 0.5;
                              }
                              setTutorialTime(targetTime);
                            };

                            return (
                              <div style={{ display: 'flex', gap: '8px', justifyContent: 'center', flexWrap: 'wrap', marginBottom: '16px' }}>
                                <button 
                                  className="btn btn-secondary" 
                                  onClick={() => jumpToStroke(isIntro ? -1 : currentStrokeIndex - 1)}
                                  disabled={isIntro}
                                  style={{ padding: '6px 14px', fontSize: '13px', width: 'auto' }}
                                >
                                  Previous Stroke
                                </button>
                                <button 
                                  className="btn btn-primary" 
                                  onClick={() => setPlaying(!playing)}
                                  style={{ padding: '6px 18px', fontSize: '13px', width: 'auto', backgroundColor: '#ec4899', borderColor: '#ec4899', fontWeight: 'bold', display: 'flex', alignItems: 'center', gap: '6px' }}
                                >
                                  {playing ? <Pause size={14} /> : <Play size={14} />}
                                  {playing ? "Pause" : "Play"}
                                </button>
                                <button 
                                  className="btn btn-secondary" 
                                  onClick={() => jumpToStroke(isIntro ? 0 : currentStrokeIndex + 1)}
                                  disabled={currentStrokeIndex >= structureData.tutorial.length - 1}
                                  style={{ padding: '6px 14px', fontSize: '13px', width: 'auto' }}
                                >
                                  Next Stroke
                                </button>
                                <button 
                                  className="btn btn-secondary" 
                                  onClick={() => jumpToStroke(currentStrokeIndex)}
                                  disabled={isIntro}
                                  style={{ padding: '6px 12px', fontSize: '13px', width: 'auto' }}
                                >
                                  Replay Stroke
                                </button>
                                <button 
                                  className="btn btn-secondary" 
                                  onClick={() => { setTutorialTime(-3.0); setPlaying(true); }}
                                  style={{ padding: '6px 12px', fontSize: '13px', width: 'auto' }}
                                >
                                  Restart Tutorial
                                </button>
                              </div>
                            );
                          })()}

                          {/* Speed Selector */}
                          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px', fontSize: '13px', marginBottom: '16px', flexWrap: 'wrap' }}>
                            <span style={{ color: 'var(--text-muted)' }}>Speed:</span>
                            {[0.25, 0.5, 1.0, 1.5, 2.0].map((s) => (
                              <button
                                key={s}
                                onClick={() => setSpeed(s)}
                                style={{
                                  padding: '4px 8px',
                                  fontSize: '11px',
                                  borderRadius: '4px',
                                  border: '1px solid',
                                  borderColor: speed === s ? '#ec4899' : 'rgba(255, 255, 255, 0.2)',
                                  backgroundColor: speed === s ? 'rgba(236, 72, 153, 0.15)' : 'transparent',
                                  color: speed === s ? '#ec4899' : 'var(--text-color)',
                                  cursor: 'pointer',
                                  fontWeight: speed === s ? 'bold' : 'normal'
                                }}
                              >
                                {s}x
                              </button>
                            ))}
                          </div>

                          {/* Auto Play & Fullscreen & Download */}
                          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '16px', fontSize: '13px', flexWrap: 'wrap' }}>
                            <label style={{ display: 'flex', alignItems: 'center', gap: '6px', cursor: 'pointer', color: 'var(--text-color)' }}>
                              <input 
                                type="checkbox" 
                                checked={autoPlay} 
                                onChange={(e) => setAutoPlay(e.target.checked)}
                                style={{ accentColor: '#ec4899' }}
                              />
                              Auto Play Strokes
                            </label>
                            
                            <span style={{ color: 'rgba(255,255,255,0.2)' }}>|</span>
                            
                            <button 
                              onClick={toggleFullscreen}
                              style={{ display: 'flex', alignItems: 'center', gap: '4px', background: 'none', border: 'none', color: 'var(--text-color)', cursor: 'pointer', fontSize: '13px', fontWeight: '500' }}
                            >
                              <Maximize2 size={14} /> Fullscreen
                            </button>

                            <span style={{ color: 'rgba(255,255,255,0.2)' }}>|</span>

                            <button 
                              onClick={handleDownloadVideo}
                              style={{ display: 'flex', alignItems: 'center', gap: '4px', background: 'none', border: 'none', color: '#ec4899', cursor: 'pointer', fontSize: '13px', fontWeight: 'bold' }}
                            >
                              <Download size={14} /> Download Video
                            </button>

                            <span style={{ color: 'rgba(255,255,255,0.2)' }}>|</span>

                            <button 
                              onClick={() => setDebugMode(!debugMode)}
                              style={{ background: 'none', border: 'none', color: debugMode ? '#22c55e' : '#eab308', cursor: 'pointer', fontSize: '13px', fontWeight: 'bold' }}
                            >
                              Debug Mode: {debugMode ? "ON" : "OFF"}
                            </button>

                            <span style={{ color: 'rgba(255,255,255,0.2)' }}>|</span>

                            <button 
                              onClick={() => { setPlaying(false); setTutorialActive(false); }}
                              style={{ background: 'none', border: 'none', color: '#ef4444', cursor: 'pointer', fontSize: '13px', fontWeight: 'bold' }}
                            >
                              Exit Tutorial
                            </button>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}

            <div className="preview-actions" style={{ borderTop: '1px solid var(--border-color)', paddingTop: '24px' }}>
              <button 
                type="button" 
                className="btn btn-secondary"
                onClick={handleRemove}
                style={{ width: 'auto' }}
              >
                <RefreshCw size={16} /> Analyze Another Image
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
