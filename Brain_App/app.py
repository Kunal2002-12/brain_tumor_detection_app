import base64
import os

import cv2
import numpy as np
import streamlit as st
from PIL import Image
from keras.models import load_model
from keras.utils import normalize

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'BrainTumor10EpochsCategorical.h5')
BG_PATH = os.path.join(BASE_DIR, 'static', 'bg.webp')
ALLOWED_TYPES = ['png', 'jpg', 'jpeg', 'webp', 'bmp']
INPUT_SIZE = 64


@st.cache_resource(show_spinner="Loading model...")
def get_model():
    """Load the model once and share it across all users and reruns."""
    return load_model(MODEL_PATH)


def decode_image(data):
    """Turn uploaded bytes into an OpenCV BGR image (None if not an image)."""
    return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)


def preprocess(image):
    """Apply exactly the same preprocessing used in mainTrain.py."""
    img = Image.fromarray(image)
    img = img.resize((INPUT_SIZE, INPUT_SIZE))
    img = np.array(img).astype('float32')
    input_img = np.expand_dims(img, axis=0)
    # Training used keras.utils.normalize(x, axis=1), so inference must too.
    return normalize(input_img, axis=1)


def predict(image):
    """Return (message, ok, probabilities). ok is False when the image is rejected."""
    if image is None:
        return "Not a valid image. Please upload a proper picture.", False, None

    if image.shape[0] < 50 or image.shape[1] < 50:
        return "Image too small. Please upload a clearer brain scan.", False, None

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    avg_pixel = np.mean(gray)
    if avg_pixel < 10 or avg_pixel > 245:
        return "Image is too dark or too bright to be a valid brain scan.", False, None

    try:
        probs = get_model().predict(preprocess(image), verbose=0)[0]
    except Exception as e:
        print("Error:", e)
        return "Could not process the image. Make sure it is a valid brain scan.", False, None

    if int(np.argmax(probs)) == 1:
        return "Brain Tumor Detected", True, probs
    return "No Brain Tumor Detected", True, probs


def add_styles():
    bg_css = ""
    if os.path.exists(BG_PATH):
        with open(BG_PATH, 'rb') as f:
            bg = base64.b64encode(f.read()).decode()
        bg_css = f"""
        .stApp {{
            background: url("data:image/webp;base64,{bg}") no-repeat center center fixed;
            background-size: cover;
        }}"""
    st.markdown(f"""
    <style>
        {bg_css}
        .block-container {{
            background: rgba(0, 0, 0, 0.6);
            border-radius: 20px;
            box-shadow: 0 0 15px rgba(0, 255, 255, 0.5);
            margin-top: 60px;
            max-width: 650px;
            padding: 2.5rem;
        }}
        .title {{
            font-size: 2.5em;
            font-weight: 700;
            text-align: center;
            background: linear-gradient(to right, #00f7ff, #6f00ff, #00ffae);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
    </style>
    """, unsafe_allow_html=True)


def main():
    st.set_page_config(page_title="Brain Tumor Detection", page_icon="🧠", layout="centered")
    add_styles()

    st.markdown('<div class="title">🧠 Brain Tumor Detection</div>', unsafe_allow_html=True)
    st.write("Upload a brain MRI image and the model will predict whether a tumor is present.")

    file = st.file_uploader("Upload a brain MRI image", type=ALLOWED_TYPES)

    if file is not None:
        image = decode_image(file.getvalue())
        with st.spinner("Analyzing..."):
            message, ok, probs = predict(image)

        if not ok:
            st.error(f"❌ {message}")
        else:
            confidence = float(np.max(probs)) * 100
            if message == "Brain Tumor Detected":
                st.error(f"🔴 {message}")
            else:
                st.success(f"✅ {message}")
            st.metric("Confidence", f"{confidence:.1f}%")
            st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), caption="Uploaded image", width="stretch")

    st.caption("⚠️ Educational project only. Not a medical device and not a substitute "
               "for diagnosis by a qualified professional.")


if __name__ == '__main__':
    main()
