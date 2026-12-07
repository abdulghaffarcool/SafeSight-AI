# SafeSight-AI

**AI-powered workplace safety monitoring using computer vision and deep learning.**

SafeSight-AI is a computer vision prototype that analyzes construction-site images to detect people, Personal Protective Equipment (PPE), and potential PPE compliance issues.

It uses a custom-trained YOLO26n model, a FastAPI backend, and a React + TypeScript dashboard to provide visual detection results and analysis summaries.

## Features

- **PPE detection:** Detects helmets, gloves, safety vests, boots, and goggles.
- **Potential violation detection:** Identifies possible missing PPE, including helmets, gloves, vests, boots, and goggles.
- **Person detection:** Identifies people in construction-site images.
- **Image analysis:** Upload JPEG, PNG, and WebP images.
- **Visual results:** Displays annotated images with detection bounding boxes and labels.
- **Analysis summary:** Shows detection counts, potential violations, and individual confidence scores.
- **REST API:** Provides image-analysis and annotated-image endpoints.
- **CPU inference:** Runs locally without requiring a GPU or paid AI services.

## Screenshots

### Dashboard

![SafeSight AI Dashboard](docs/screenshots/dashboard.png)

### PPE Detection Results

![SafeSight AI Detection Results](docs/screenshots/detection-results.png)

## Application Architecture

```mermaid
flowchart TD
    A[React + TypeScript Dashboard]
    B[FastAPI REST API]
    C[Image Validation and Processing]
    D[YOLO26n PPE Detection Model]
    E[Detection Results and JSON]
    F[Annotated Image]

    A -->|Upload Image| B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> B
    F --> B
    B -->|Analysis Response| A
    B -->|Annotated Image| A
```

## Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python, TypeScript |
| Deep Learning | PyTorch, Ultralytics YOLO26n |
| Computer Vision | OpenCV |
| Backend | FastAPI, Pydantic |
| Frontend | React, Vite, TypeScript |
| Model Training | Google Colab, NVIDIA Tesla T4 GPU |
| Local Inference | CPU (GPU optional) |
| Version Control | Git, GitHub |

## Model Training and Evaluation

The custom PPE detection model was trained using a Construction-PPE dataset.

**Training configuration**

- Model: YOLO26n
- Training epochs: 100
- Image size: 640 × 640
- Training images: 800
- Validation images: 200
- Number of classes: 12
- Training environment: Google Colab with NVIDIA Tesla T4 GPU

**Validation results**

| Metric | Result |
|---|---:|
| Precision | 88.97% |
| Recall | 69.75% |
| mAP@50 | 76.05% |
| mAP@50-95 | 54.79% |

The model recognizes the following classes:

- helmet
- gloves
- vest
- boots
- goggles
- Person
- no_helmet
- no_goggle
- no_gloves
- no_boots
- forklift
- no_vest

**Model checkpoint:** `best.pt`

The trained model is not included in the Git repository. Place the checkpoint at:

```text
models/ppe/best.pt
```

## Project Structure

```text
SafeSight-AI/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── detection.py
│   │   │       └── health.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── cv/
│   │   │   └── detector.py
│   │   ├── schemas/
│   │   │   └── detection.py
│   │   └── main.py
│   ├── storage/
│   │   ├── uploads/
│   │   └── results/
│   ├── requirements.in
│   ├── requirements.txt
│   └── run_detection.py
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
│
├── models/
│   └── ppe/
│       └── best.pt
│
├── sample-data/
│   ├── images/
│   └── expected-results/
│
├── .gitignore
├── LICENSE
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11
- Node.js and npm
- Git
- Trained YOLO26n model checkpoint (`best.pt`)

### 1. Clone the repository

```powershell
git clone https://github.com/abdulghaffarcool/SafeSight-AI.git

cd SafeSight-AI
```

### 2. Set up the Python environment

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install -r backend\requirements.txt
```

### 3. Add the trained model

Create the model directory if it does not exist:

```powershell
New-Item -ItemType Directory -Force models\ppe
```

Copy the trained `best.pt` checkpoint into:

```text
models/ppe/best.pt
```

### 4. Start the backend

From the project root:

```powershell
python -m uvicorn app.main:app --app-dir backend --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Start the frontend

Open another terminal:

```powershell
cd frontend

npm install

npm run dev
```

Frontend URL:

```text
http://127.0.0.1:5173
```

Upload a construction-site image and select **Analyze** to view the detection results.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome endpoint |
| GET | `/api/health` | API and model health status |
| POST | `/api/detection/analyze` | Analyze an uploaded image |
| GET | `/api/detection/{analysis_id}/image` | Retrieve annotated image |

## Project Principles

- CPU-compatible inference by default.
- Optional GPU acceleration.
- No mandatory paid services or API keys.
- Reproducible Python dependencies.
- Public source code.
- Clear separation between frontend, backend, and computer vision components.

## Known Limitations

- Detection accuracy depends on image quality, lighting, camera angle, and object visibility.
- Some missing-PPE predictions may be incorrect.
- The model can produce contradictory detections, such as detecting both boots and missing boots.
- Small or partially obscured PPE objects may be difficult to detect.
- Current implementation analyzes individual images, not live video streams.
- Potential violations require human verification.

**Important:** SafeSight-AI is a portfolio and demonstration project. Its predictions are not certified safety assessments and must not be used as the sole basis for workplace safety decisions.

## License

This project is licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)**.

## Dataset Attribution

This project uses selected images from the Ultralytics Construction-PPE dataset.

**Attribution:** Ultralytics Construction-PPE Dataset, Ultralytics team, November 2026, licensed under CC BY 4.0.

- Dataset: https://platform.ultralytics.com/ultralytics/datasets/construction-ppe
- Documentation: https://docs.ultralytics.com/datasets/detect/construction-ppe
- License: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)

Five unmodified sample images from the dataset's validation split are included for demonstration purposes and redistributed under CC BY 4.0.

The trained model and detection outputs are separate project artifacts; their licensing and evaluation should not be assumed to be identical to the dataset's license.