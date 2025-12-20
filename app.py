from flask import Flask, render_template, request
from tensorflow import keras
import numpy as np
from PIL import Image
import io
import base64

app = Flask(__name__)

MODEL_PATH = 'cat_dog_cnn_model.h5'
model = keras.models.load_model(MODEL_PATH)
with open('labels.txt', 'r') as f:
    labels = [line.strip() for line in f.readlines()]

def preprocess_image(image_file):
    """Preprocess the uploaded image for model prediction"""
    img = Image.open(io.BytesIO(image_file.read()))
    if img.mode != 'RGB':
        img = img.convert('RGB')
    img = img.resize((256, 256))
    img_array = np.array(img)
    img_array = img_array / 255.0
    img_array = np.expand_dims(img_array, axis=0)
    return img_array

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/', methods=['POST'])
def predict():
    try:
        if 'imagefile' not in request.files:
            return render_template('index.html', prediction='No file uploaded')
        file = request.files['imagefile']
        if file.filename == '':
            return render_template('index.html', prediction='No file selected')
        image_bytes = file.read()
        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
        image_data = f"data:image/jpeg;base64,{image_base64}"
        file.seek(0)
        img_array = preprocess_image(file)
        predictions = model.predict(img_array)
        confidence_score = predictions[0][0]
        if confidence_score > 0.5:
            predicted_label = labels[1]
            confidence = confidence_score * 100
        else:

            predicted_label = labels[0]
            confidence = (1 - confidence_score) * 100
        prediction_text = f"{predicted_label}" 
        return render_template('index.html', 
                             prediction=prediction_text,
                             confidence=f"{confidence:.1f}",
                             image_data=image_data)
    except Exception as e:
        print(f"Error details: {str(e)}")
        import traceback
        traceback.print_exc()
        return render_template('index.html', prediction=f'Error: {str(e)}')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=7860)