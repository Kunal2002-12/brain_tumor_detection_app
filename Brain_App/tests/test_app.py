"""Unit tests for the prediction logic in app.py.

Run from the Brain_App folder:  pytest -v
"""
import os

import cv2
import numpy as np

from app import BASE_DIR, decode_image, predict

SAMPLES = os.path.join(BASE_DIR, "samples")


# ---------- decode_image ----------

def test_decode_image_rejects_non_image_bytes():
    assert decode_image(b"this is not an image") is None


def test_decode_image_reads_a_real_image():
    with open(os.path.join(SAMPLES, "pred5.jpg"), "rb") as f:
        image = decode_image(f.read())
    assert image is not None
    assert image.ndim == 3  # height x width x colour channels


# ---------- predict: images that must be rejected ----------

def test_predict_rejects_none():
    message, ok, probs = predict(None)
    assert not ok
    assert probs is None
    assert "Not a valid image" in message


def test_predict_rejects_tiny_image():
    tiny = np.full((20, 20, 3), 128, dtype=np.uint8)
    message, ok, _ = predict(tiny)
    assert not ok
    assert "too small" in message


def test_predict_rejects_black_image():
    black = np.zeros((100, 100, 3), dtype=np.uint8)
    message, ok, _ = predict(black)
    assert not ok
    assert "too dark or too bright" in message


def test_predict_rejects_white_image():
    white = np.full((100, 100, 3), 255, dtype=np.uint8)
    message, ok, _ = predict(white)
    assert not ok
    assert "too dark or too bright" in message


# ---------- predict: the real model ----------

def test_predict_detects_tumor_in_sample():
    image = cv2.imread(os.path.join(SAMPLES, "pred5.jpg"))
    message, ok, probs = predict(image)
    assert ok
    assert message == "Brain Tumor Detected"
    assert len(probs) == 2
    assert abs(float(np.sum(probs)) - 1.0) < 1e-3  # softmax output sums to 1
