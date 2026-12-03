import os
import uuid

import cv2
import numpy as np
from PIL import Image
from keras.models import load_model
from keras.utils import normalize
from flask import Flask, render_template, request, url_for
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'BrainTumor10EpochsCategorical.h5')
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploaded')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'bmp'}
INPUT_SIZE = 64

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5 MB

model = load_model(MODEL_PATH)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def preprocess(image):
    """Apply exactly the same preprocessing used in mainTrain.py."""
    img = Image.fromarray(image)
    img = img.resize((INPUT_SIZE, INPUT_SIZE))
    img = np.array(img).astype('float32')
    input_img = np.expand_dims(img, axis=0)
    # Training used keras.utils.normalize(x, axis=1), so inference must too.
    return normalize(input_img, axis=1)


def predict_image(filepath):
    try:
        image = cv2.imread(filepath)

        if image is None:
            return "❌ Not a valid image. Please upload a proper picture."

        # Check if image size is too small
        if image.shape[0] < 50 or image.shape[1] < 50:
            return "❌ Image too small. Please upload a clearer brain scan."

        # Convert to grayscale and check average intensity
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        avg_pixel = np.mean(gray)

        if avg_pixel < 10 or avg_pixel > 245:
            return "❌ Image is too dark or too bright to be a valid brain scan."

        prediction = model.predict(preprocess(image), verbose=0)
        result = np.argmax(prediction, axis=1)[0]

        return "✅ Brain Tumor Detected" if result == 1 else "✅ No Brain Tumor Detected"

    except Exception as e:
        print("Error:", e)
        return "❌ Could not process the image. Make sure it is a valid brain scan."


@app.errorhandler(413)
def file_too_large(e):
    return render_template('index.html', result="❌ File too large. Maximum size is 5 MB.",
                           image_url=None), 413


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files.get('file')
        if file is None or file.filename == '':
            return render_template('index.html', result="❌ Please choose an image to upload.",
                                   image_url=None)
        if not allowed_file(file.filename):
            return render_template('index.html',
                                   result="❌ Unsupported file type. Use PNG, JPG, JPEG, WEBP or BMP.",
                                   image_url=None)

        filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        result = predict_image(filepath)
        if result.startswith("❌"):
            # Rejected upload: don't keep it on disk or show it.
            os.remove(filepath)
            return render_template('index.html', result=result, image_url=None)
        image_url = url_for('static', filename=f'uploaded/{filename}')
        return render_template('index.html', result=result, image_url=image_url)
    return render_template('index.html', result=None, image_url=None)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)
