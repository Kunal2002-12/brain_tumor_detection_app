# syntax=docker/dockerfile:1

# 1. Base image: small Linux with Python 3.11 (TensorFlow supports 3.11)
FROM python:3.11-slim

# 2. Settings
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TF_CPP_MIN_LOG_LEVEL=2 \
    PIP_DEFAULT_TIMEOUT=30 \
    PORT=8501

# 3. Work inside /app, and create a normal (non-root) user to run the app
WORKDIR /app
RUN useradd --create-home appuser

# 4. Install libraries first, so changing app code doesn't reinstall TensorFlow.
#    - If wheels/ has .whl files (made by download_wheels.ps1), install from them
#      with no internet. Use this when Docker can't reach PyPI on your network.
#    - Otherwise install from PyPI, with few retries so a blocked network fails
#      in a couple of minutes instead of hanging for hours.
#    - The pip cache is kept between builds but never ends up in the image.
COPY requirements.txt .
RUN --mount=type=bind,source=wheels,target=/wheels \
    --mount=type=cache,target=/root/.cache/pip \
    if ls /wheels/*.whl >/dev/null 2>&1; then \
        echo "Installing from local wheels/ folder (offline)"; \
        pip install --no-index --find-links /wheels -r requirements.txt; \
    else \
        echo "Installing from PyPI"; \
        pip install --retries 2 -r requirements.txt; \
    fi

# 5. Copy only what the app needs (wheels/ is never copied into the image)
COPY --chown=appuser:appuser app.py BrainTumor10EpochsCategorical.h5 ./
COPY --chown=appuser:appuser .streamlit ./.streamlit
COPY --chown=appuser:appuser static ./static
USER appuser

# 6. Streamlit's port
EXPOSE 8501

# 7. Docker checks this page to know the app is healthy
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://localhost:{os.environ.get(\"PORT\", \"8501\")}/_stcore/health', timeout=4)"

# 8. Start the Streamlit app
CMD ["sh", "-c", "streamlit run app.py --server.port=${PORT} --server.address=0.0.0.0"]
