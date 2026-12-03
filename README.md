# 🧠 Brain Tumor Detection

A [Streamlit](https://streamlit.io) web app that uses a convolutional neural network (CNN) to classify a brain MRI image as **tumor** or **no tumor**. Upload an image in the browser and the app shows the prediction, its confidence and the uploaded scan. It runs locally or in Docker.

> ⚠️ **Disclaimer:** This is an educational project. It is **not** a medical device and must not be used for diagnosis. Always consult a qualified medical professional.

---

## Features

- Upload a brain MRI image (PNG, JPG, JPEG, WEBP or BMP, up to 5 MB) and get an instant prediction with a confidence score
- Basic image checks: rejects files that aren't images, very small images, and images that are almost entirely black or white
- Images are processed in memory and never saved to disk
- Docker image included, ready to deploy on [Render](https://render.com) with the included `render.yaml`

## Tech stack

| Layer | Tools |
|---|---|
| Model | TensorFlow / Keras 3 (CNN) |
| Image processing | OpenCV, Pillow, NumPy |
| Web UI | Streamlit |
| Container | Docker |

## Project structure

```
brain_tumor_detection_app/
├── .github/workflows/ci-cd.yml         # CI/CD: lint, tests, Docker build, deploy
├── render.yaml                         # Render deployment blueprint (Docker)
├── README.md
└── Brain_App/
    ├── app.py                          # Streamlit web app
    ├── mainTrain.py                    # Model training script
    ├── mainTest.py                     # Predict one image from the command line
    ├── BrainTumor10EpochsCategorical.h5  # Trained model used by the app
    ├── requirements.txt
    ├── Dockerfile
    ├── .dockerignore
    ├── download_wheels.ps1             # Offline package download for slow/blocked networks
    ├── wheels/                         # Downloaded packages (git-ignored)
    ├── .streamlit/
    │   └── config.toml                 # Upload limit, dark theme, headless mode
    ├── pytest.ini                      # pytest settings
    ├── tests/                          # Unit tests (run with: pytest)
    ├── samples/                        # Example MRI images for testing
    └── static/
        └── bg.webp                     # Background image
```

## Getting started

### Prerequisites

- **Python 3.10 – 3.12.** TensorFlow does not support Python 3.14 yet.
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Kunal2002-12/brain_tumor_detection_app.git
cd brain_tumor_detection_app
```

### 2. Create and activate a virtual environment

**Windows (PowerShell)**
```powershell
py -3.10 -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r Brain_App/requirements.txt
```

### 4. Run the app

```bash
streamlit run Brain_App/app.py
```

Open **http://localhost:8501** in your browser and upload an MRI image. You can try the images in `Brain_App/samples/`.

## Running with Docker

Build the image and start a container (from the repo root):

```bash
docker build -t brain-tumor-app Brain_App
docker run -p 8501:8501 brain-tumor-app
```

Then open **http://localhost:8501**.

### If the build hangs or times out at `pip install`

Some networks (often office or campus networks) block Docker from reaching PyPI even though your computer can reach it. In that case, download the packages on your computer first and let Docker install them offline:

```powershell
.\Brain_App\download_wheels.ps1          # downloads ~450 MB into Brain_App/wheels/ (once)
docker build -t brain-tumor-app Brain_App
```

The build prints `Installing from local wheels/ folder (offline)` and finishes in a few minutes. Run the script again whenever `requirements.txt` changes. The `wheels/` folder is git-ignored and is never copied into the image. If it is empty, the build installs from PyPI as usual.

The container runs Streamlit on the port in the `PORT` environment variable (8501 by default), as a non-root user, with a health check on `/_stcore/health`.

## Command-line prediction

Classify a single image without starting the web server:

```bash
python Brain_App/mainTest.py Brain_App/samples/pred5.jpg
```

Example output:
```
probabilities [no, yes]: [0.001 0.999]
result: Tumor
```

## Model

| Property | Value |
|---|---|
| Input | 64 × 64 × 3 image |
| Architecture | 3 × (Conv2D 32 → ReLU → MaxPool) → Flatten → Dense 64 → Dropout 0.5 → Dense 2 (softmax) |
| Loss / optimizer | Categorical cross-entropy / Adam |
| Training | 10 epochs, batch size 16, 80/20 train/validation split |
| Preprocessing | Resize to 64 × 64, then `keras.utils.normalize(x, axis=1)` |
| Classes | `0` = no tumor, `1` = tumor |

The app and `mainTest.py` use the same preprocessing as training. Keep them in sync if you retrain with a different method.

### Retraining

1. Put your dataset in two folders, `yes/` (tumor) and `no/` (no tumor), with `.jpg` images in each.
2. In `Brain_App/mainTrain.py`, set `image_dict` to the dataset folder.
3. Install scikit-learn (`pip install scikit-learn`) and run:
   ```bash
   cd Brain_App
   python mainTrain.py
   ```
   This writes a new `BrainTumor10EpochsCategorical.h5`.

## Deploying to Render

1. Push this repository to GitHub.
2. On Render, click **New → Blueprint** and select the repository.
3. Render reads `render.yaml` from the repo root, builds the Docker image from `Brain_App/Dockerfile` and starts Streamlit on the port Render provides.

TensorFlow needs a few hundred MB of RAM, so keep an eye on memory in the Render dashboard if you use the free plan (512 MB).

## Limitations

- The model only knows two classes, so it gives a tumor / no-tumor answer for **any** image that passes the basic checks, even one that isn't a brain scan.
- It is trained on a small dataset at low resolution (64 × 64), so accuracy on real clinical images isn't guaranteed.
- MRI scans with very large black backgrounds may be rejected by the brightness check.

## License

No license has been chosen yet. Add a `LICENSE` file if you want others to reuse this code.
