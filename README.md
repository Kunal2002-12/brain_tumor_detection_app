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
├── .github/workflows/ci-cd.yml         # CI/CD: lint, tests, Docker build, Render deploy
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
    ├── pytest.ini
    ├── tests/                          # Unit tests (pytest)
    ├── wheels/                         # Downloaded packages (git-ignored)
    ├── .streamlit/
    │   └── config.toml                 # Upload limit, dark theme, headless mode
    ├── samples/                        # Example MRI images for testing
    └── static/
        └── bg.webp                     # Background image
```

## Getting started

You can run the app in two ways:

- **[With Python](#option-a-run-with-python)**: install the packages in a virtual environment.
- **[With Docker](#option-b-run-with-docker)**: no Python setup needed. Recommended if you just want to try the app.

### Prerequisites

- Git
- For Option A: **Python 3.10 – 3.12** (3.11 recommended; CI and the Docker image use 3.11). TensorFlow does not support Python 3.14 yet.
- For Option B: [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows / macOS) or Docker Engine (Linux)

### 1. Clone the repository

```bash
git clone https://github.com/Kunal2002-12/brain_tumor_detection_app.git
cd brain_tumor_detection_app
```

## Option A: Run with Python

### 1. Create and activate a virtual environment

**Windows (PowerShell)**
```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install --upgrade pip
pip install -r Brain_App/requirements.txt
```

### 3. Run the app

```bash
streamlit run Brain_App/app.py
```

Open **http://localhost:8501** in your browser and upload an MRI image. You can try the images in `Brain_App/samples/`.

## Option B: Run with Docker

All commands run from the repo root. They work the same in PowerShell, macOS and Linux.

### 1. Build the image

```bash
docker build -t brain-tumor-app Brain_App
```

The first build downloads TensorFlow and takes a few minutes. Later builds are fast: if you only change `app.py`, the installed packages are reused from the cache.

### 2. Start a container

```bash
docker run --rm -p 8501:8501 brain-tumor-app
```

Open **http://localhost:8501** and upload an MRI image (try `Brain_App/samples/`). Press `Ctrl+C` to stop; `--rm` removes the container when it stops.

### Run it in the background

```bash
docker run -d --name brain-tumor-app -p 8501:8501 brain-tumor-app
docker ps                          # STATUS shows "(healthy)" after about a minute
docker logs -f brain-tumor-app     # follow the logs (Ctrl+C stops following, not the app)
docker stop brain-tumor-app        # stop it
docker rm brain-tumor-app          # remove it
```

### Use a different port

If port 8501 is already in use, map another port on your computer to the container:

```bash
docker run --rm -p 8080:8501 brain-tumor-app      # then open http://localhost:8080
```

### After changing the code

Rebuild the image, then start a new container:

```bash
docker build -t brain-tumor-app Brain_App
docker run --rm -p 8501:8501 brain-tumor-app
```

Only the files listed in `Brain_App/.dockerignore` go into the image (`app.py`, the model, `.streamlit/`, `static/` and `requirements.txt`). If you add a new file the app needs, add it to both `.dockerignore` and the `COPY` lines in the `Dockerfile`.

### How the container runs

- Base image: `python:3.11-slim`
- Runs as a non-root user (`appuser`)
- Streamlit listens on the port in the `PORT` environment variable (8501 by default). Render sets `PORT` itself.
- Docker checks `/_stcore/health` every 30 seconds to report whether the app is healthy

### If the build hangs or times out at `pip install`

Some networks (often office or campus networks) block Docker from reaching PyPI even though your computer can reach it. In that case, download the packages on your computer first and let Docker install them offline:

```powershell
.\Brain_App\download_wheels.ps1          # downloads ~450 MB into Brain_App/wheels/ (once)
docker build -t brain-tumor-app Brain_App
```

The build prints `Installing from local wheels/ folder (offline)` and finishes in a few minutes. Run the script again whenever `requirements.txt` changes. The `wheels/` folder is git-ignored and is never copied into the image. If it is empty, the build installs from PyPI as usual.

The Dockerfile uses BuildKit features (`RUN --mount`). Docker Desktop and recent Docker Engine versions use BuildKit by default. On an older Docker, run `DOCKER_BUILDKIT=1 docker build ...`.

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

## Running the tests

```bash
cd Brain_App
pip install pytest
pytest -v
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

## CI/CD

GitHub Actions ([`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml)) runs on every pull request and every push to `main`:

1. **lint**: `ruff` checks `Brain_App` for syntax errors and undefined names
2. **test**: installs the requirements on Python 3.11, runs `pytest` and predicts a sample image with `mainTest.py`
3. **build**: builds the Docker image (only if lint and test pass)
4. **deploy** (`main` only): calls the Render deploy hook, so Render deploys only code that passed CI

## Deploying to Render

1. Push this repository to GitHub.
2. On Render, click **New → Blueprint** and select the repository.
3. Render reads `render.yaml` from the repo root and creates a Docker web service that builds `Brain_App/Dockerfile` and starts Streamlit on the port Render provides.
4. `render.yaml` sets `autoDeploy: false`, so Render doesn't deploy on every push. Deploys come from CI instead:
   - In the Render service, open **Settings → Deploy Hook** and copy the URL.
   - On GitHub, open **Settings → Secrets and variables → Actions** and add a repository secret named `RENDER_DEPLOY_HOOK` with that URL.

Now every push to `main` that passes lint, tests and the Docker build is deployed automatically.

TensorFlow needs a few hundred MB of RAM, so keep an eye on memory in the Render dashboard if you use the free plan (512 MB). Free instances also sleep when idle, so the first request after a while can take about a minute.

## Limitations

- The model only knows two classes, so it gives a tumor / no-tumor answer for **any** image that passes the basic checks, even one that isn't a brain scan.
- It is trained on a small dataset at low resolution (64 × 64), so accuracy on real clinical images isn't guaranteed.
- MRI scans with very large black backgrounds may be rejected by the brightness check.

## License

No license has been chosen yet. Add a `LICENSE` file if you want others to reuse this code.
