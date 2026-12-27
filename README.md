# MathVerse — AI-Powered Handwritten Number Recognition & Mathematics Tutor

MathVerse is a full-stack educational AI platform that recognizes single and multi-digit handwritten numbers (such as `67`, `125`, `908`, or `2048`) from an interactive drawing canvas or uploaded image, computes exact mathematical properties using a deterministic Python engine, and explains concepts step-by-step with Google Gemini.

## Architecture

- **Frontend (`frontend/`)**: Next.js (App Router), TypeScript, Tailwind CSS, shadcn/ui components, Lucide icons, HTML5 Canvas API.
- **Backend (`backend/`)**: FastAPI, Pydantic, NumPy, Pillow, OpenCV (`cv2`) contour segmentation & 28×28 MNIST center-of-mass normalization.
- **Machine Learning (`backend/app/ml/`)**: Custom TensorFlow/Keras CNN trained on the MNIST dataset (60,000 train/val + 10,000 test images).
- **Deterministic Math Engine (`backend/app/math_engine/`)**: Ground-truth Python computation for arithmetic, place value, face value, expanded form, parity, squares/cubes, prime factorization, and divisibility.
- **AI Tutor (`backend/app/tutor/`)**: Google Gemini API (`google-genai`) grounded by the Python math engine so explanations are conversational while arithmetic remains 100% accurate.

## Project Structure

```text
MathVerse/
├── .env.example
├── .gitignore
├── README.md
├── backend/
│   ├── requirements.txt
│   ├── artifacts/               # Saved mnist_cnn.keras & training_metrics.json
│   ├── app/
│   │   ├── main.py              # FastAPI REST endpoints
│   │   ├── config.py            # Environment settings
│   │   ├── schemas.py           # Pydantic request/response models
│   │   ├── ml/
│   │   │   ├── train_cnn.py     # MNIST CNN training & evaluation script
│   │   │   └── predictor.py     # Reusable digit prediction utility
│   │   ├── vision/
│   │   │   └── segmenter.py     # Multi-digit OpenCV segmentation pipeline
│   │   ├── math_engine/
│   │   │   └── engine.py        # Deterministic mathematical engine
│   │   └── tutor/
│   │       └── gemini_tutor.py  # Gemini API tutor integration
│   └── tests/
│       └── test_api_and_engines.py
└── frontend/
    ├── package.json
    ├── .env.local
    └── src/
        ├── app/
        │   ├── page.tsx         # Landing page
        │   └── workspace/page.tsx
        ├── components/          # UI & workspace components
        └── lib/                 # Typed API client & contracts
```

## Setup & Running Locally

### 1. Configure Environment Variables

Copy `.env.example` to `backend/.env` (or root `.env`) and add your Google Gemini API key:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Keep `GEMINI_API_KEY` on the backend only—never expose it in `frontend/.env.local`.

### 2. Backend Setup & CNN Training

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Train & evaluate the custom MNIST CNN (saves artifacts/mnist_cnn.keras)
python -m app.ml.train_cnn

# Start the FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000` in your browser.

## API Endpoints

- `GET /health` — Backend health, CNN model status, and Gemini configuration check
- `POST /api/recognize` — Multipart image upload multi-digit recognition
- `POST /api/recognize/canvas` — Base64 HTML canvas drawing multi-digit recognition
- `POST /api/math/analyze` — Deterministic number analysis (place value, expanded form, parity, factors, divisibility)
- `POST /api/tutor/chat` — Context-aware Gemini AI math tutor backed by deterministic Python calculations

## Multi-Digit Segmentation Notes

MNIST contains individual 28×28 digits. MathVerse segments multi-digit drawings left-to-right using Otsu thresholding, morphological noise removal, vertical-fragment merging, and center-of-mass 28×28 normalization. If digits are drawn touching or overlapping heavily, MathVerse returns an informative segmentation error asking for clearer spacing rather than guessing an incorrect number.

## Deployment

MathVerse deploys cleanly as two services:

1. **Backend (`backend/`) via Docker (Render Free, Koyeb, Railway, or Google Cloud Run)**
   - Uses [backend/Dockerfile](backend/Dockerfile) with Python 3.12 and `ai-edge-litert` running the exported `0.91 MB` `backend/artifacts/mnist_cnn.tflite` model (`99.18%` MNIST test accuracy, <100 MB runtime RAM — fits comfortably inside Render's 512 MB Free tier).
   - Set environment variables:
     - `GEMINI_API_KEY` = your Google Gemini API key
     - `GEMINI_MODEL` = `gemini-2.5-flash`
     - `CORS_ORIGINS` = `https://your-frontend-domain.vercel.app`
2. **Frontend (`frontend/`) on Vercel**
   - Set **Root Directory** to `frontend`.
   - Set environment variable:
     - `NEXT_PUBLIC_API_BASE_URL` = `https://your-backend-domain` (no trailing slash).
