# 1. Base image: small Linux with Python 3.11 (TensorFlow supports 3.11)
FROM python:3.11-slim

# 2. Settings
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TF_CPP_MIN_LOG_LEVEL=2 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DEFAULT_TIMEOUT=120 \
    PORT=8501

# 3. Work inside /app
WORKDIR /app

# 4. Install libraries first (cached, so code changes don't reinstall TensorFlow)
COPY requirements.txt .
RUN pip install --retries 10 -r requirements.txt

# 5. Copy the app code, model, Streamlit config and static files
COPY . .

# 6. Run as a normal user instead of root (safer)
RUN useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

# 7. Streamlit's port
EXPOSE 8501

# 8. Docker checks this page to know the app is healthy
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://localhost:{os.environ.get(\"PORT\", \"8501\")}/_stcore/health', timeout=4)"

# 9. Start the Streamlit app
CMD ["sh", "-c", "streamlit run app.py --server.port=${PORT} --server.address=0.0.0.0"]
