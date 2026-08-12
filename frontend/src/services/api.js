const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

/**
 * Checks the health status of the FastAPI backend.
 *
 * @returns {Promise<{status: string, message: string}>}
 */
export async function checkBackendHealth() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/health`, {
      method: 'GET',
      headers: {
        Accept: 'application/json',
      },
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const result = await response.json();

    // This is a health check, NOT dot detection.
    console.log('BACKEND HEALTH:', result);

    return result;
  } catch (error) {
    console.warn('Backend connection failed:', error.message);

    return {
      status: 'offline',
      message: 'Failed to connect to KolamAI backend API',
    };
  }
}

/**
 * Uploads a Kolam image to the backend for preprocessing.
 *
 * @param {File} file - The image file to analyze
 * @returns {Promise} Response from the server
 */
export async function analyzeKolamImage(file) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/api/analyze`, {
    method: 'POST',
    body: formData,
    headers: {
      Accept: 'application/json',
    },
  });

  if (!response.ok) {
    let errorDetail = 'Image analysis request failed';

    try {
      const errorJson = await response.json();
      errorDetail = errorJson.detail || errorDetail;
    } catch (_) {
      // Keep fallback
    }

    throw new Error(errorDetail);
  }

  const result = await response.json();

  console.log('IMAGE ANALYSIS RESULT:', result);

  return result;
}

/**
 * Sends a Kolam image to the backend for dot detection.
 *
 * @param {File} file - The image file to process
 * @returns {Promise} Detection result JSON.
 */
export async function detectKolamDots(file) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/api/detect-dots`, {
    method: 'POST',
    body: formData,
    headers: {
      Accept: 'application/json',
    },
  });

  if (!response.ok) {
    let errorDetail = 'Dot detection request failed';

    try {
      const errorJson = await response.json();
      errorDetail = errorJson.detail || errorDetail;
    } catch (_) {
      // Keep fallback
    }

    throw new Error(errorDetail);
  }

  const result = await response.json();

  // THIS is the actual dot detection result.
  console.log('DOT DETECTION RESULT:', result);

  return result;
}

/**
 * Sends a Kolam image to the backend for stroke line tracing.
 *
 * @param {File} file - The image file to process
 * @returns {Promise} Line tracing result JSON
 */
export async function traceKolamLines(file) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/api/trace-lines`, {
    method: 'POST',
    body: formData,
    headers: {
      Accept: 'application/json',
    },
  });

  if (!response.ok) {
    let errorDetail = 'Line tracing request failed';

    try {
      const errorJson = await response.json();
      errorDetail = errorJson.detail || errorDetail;
    } catch (_) {
      // Keep fallback
    }

    throw new Error(errorDetail);
  }

  const result = await response.json();

  console.log('LINE TRACING RESULT:', result);

  return result;
}

/**
 * Sends a Kolam image to the backend for structural, geometric, and symmetry analysis.
 *
 * @param {File} file - The image file to analyze
 * @returns {Promise} Structural analysis result JSON
 */
export async function analyzeKolamStructure(file) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/api/analyze-structure`, {
    method: 'POST',
    body: formData,
    headers: {
      Accept: 'application/json',
    },
  });

  if (!response.ok) {
    let errorDetail = 'Structural analysis request failed';

    try {
      const errorJson = await response.json();
      errorDetail = errorJson.detail || errorDetail;
    } catch (_) {
      // Keep fallback
    }

    throw new Error(errorDetail);
  }

  const result = await response.json();

  console.log('STRUCTURAL ANALYSIS RESULT:', result);

  return result;
}