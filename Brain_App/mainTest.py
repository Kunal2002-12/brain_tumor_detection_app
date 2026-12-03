import os
import sys

import cv2
import numpy as np
from PIL import Image
from keras.models import load_model
from keras.utils import normalize

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

if len(sys.argv) < 2:
    print("Usage: python mainTest.py <path-to-image>")
    sys.exit(1)

model = load_model(os.path.join(BASE_DIR, 'BrainTumor10EpochsCategorical.h5'))

image = cv2.imread(sys.argv[1])
if image is None:
    print("Could not read image:", sys.argv[1])
    sys.exit(1)

img = Image.fromarray(image)
img = img.resize((64, 64))
img = np.array(img).astype('float32')
input_img = np.expand_dims(img, axis=0)

# Same preprocessing as mainTrain.py
input_img = normalize(input_img, axis=1)

# for categorical crossentropy
prediction = model.predict(input_img, verbose=0)
result = np.argmax(prediction, axis=1)

print("probabilities [no, yes]:", prediction[0])
print("result:", "Tumor" if result[0] == 1 else "No tumor")
