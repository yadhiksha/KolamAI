# KolamAI - Phase 1

KolamAI is an intelligent platform designed for identifying the geometric and symmetry principles behind traditional Kolam designs, and reconstructing them digitally. This project is built as part of the Smart India Hackathon (SIH12507).

This repository contains **Phase 1** of the project, establishing the foundation for frontend-backend communication, CORS, routing, and basic UI branding.

---

## Problem Statement
**SIH12507**: Identify the design principles behind Kolam designs and recreate Kolams.
Traditional Kolams represent complex mathematical, symmetry, and geometric patterns. Digitalizing and analyzing them using computer vision and geometric reconstruction forms the core challenge of this project.

---

## Technology Stack

### Frontend
- **Framework**: React (Vite-based)
- **Language**: JavaScript (ES6+)
- **Styling**: Vanilla CSS (Responsive design, Custom geometric components)

### Backend
- **Framework**: FastAPI (Python)
- **Server**: Uvicorn
- **Utilities**: python-multipart (for upcoming file upload integration)

---

## Folder Structure

```text
kolam-ai/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Header.jsx           # Responsive Header & Online Status
│   │   │   ├── KolamBackground.jsx  # SVG geometric background
│   │   │   └── FeatureCard.jsx      # Feature layout card
│   │   ├── pages/
│   │   │   ├── Home.jsx             # Main dashboard / landing page
│   │   │   ├── AnalyzePlaceholder.jsx
│   │   │   └── CreatePlaceholder.jsx
│   │   ├── services/
│   │   │   └── api.js               # Backend health-check service
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css                # Premium vanilla CSS styling
│   ├── package.json
│   └── vite.config.js
│
├── backend/
│   ├── main.py                      # FastAPI server with CORS configuration
│   ├── requirements.txt             # Phase 1 Python dependencies
│   └── .gitignore
│
├── .gitignore
└── README.md
```

---

## Installation & Setup

### Prerequisites
- [Node.js](https://nodejs.org/) (v16+)
- [Python](https://www.python.org/) (v3.8+)

---

### Backend Setup

1. **Navigate to the backend directory**:
   ```bash
   cd backend
   ```

2. **Create a virtual environment (recommended)**:
   - On Windows:
     ```bash
     python -m venv venv
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the FastAPI server**:
   ```bash
   uvicorn main:app --reload --port 8000
   ```
   The backend will be available at `http://localhost:8000`.

---

### Frontend Setup

1. **Navigate to the frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start the development server**:
   ```bash
   npm run dev
   ```
   The frontend will be available at `http://localhost:5173`.

---

## API Endpoints

- **`GET /`**: Welcome API message.
  - **Response**: `{"message": "Welcome to KolamAI API"}`
- **`GET /api/health`**: Health Check API.
  - **Response**: `{"status": "ok", "message": "KolamAI backend is running"}`

---

## Phase 1 Limitations
- No computer vision or image processing capabilities.
- No OpenCV or NumPy operations.
- Dot, grid, symmetry, and pattern detection are mock/placeholder.
- Image uploads are disabled.

---

## Planned Future Phases
- **Phase 2**: Add OpenCV and NumPy for dot grid (Pulli) and lines (Kambi) detection.
- **Phase 3**: Develop symmetry verification and geometric shape reconstruction models.
- **Phase 4**: Implement export/sharing of digital Kolam formats (SVG/PNG).
