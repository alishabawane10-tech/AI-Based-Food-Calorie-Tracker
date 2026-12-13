import os
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.layers import GlobalAveragePooling2D, Dense, Dropout
from tensorflow.keras.models import Model

FOOD_CLASSES = [
    "Idli", "Masala Dosa", "Dal Tadka", "Paneer Tikka", "Chicken Biryani",
    "Chole Bhature", "Roti", "Samosa", "Poha", "Rajma Chawal"
]

MODEL_PATH = "indian_food_cnn.keras"


def build_cnn_architecture(num_classes: int = len(FOOD_CLASSES)):
    base_model = MobileNetV2(
        weights="imagenet",
        include_top=False,
        input_shape=(224, 224, 3)
    )
    base_model.trainable = False

    x = base_model.output
    x = GlobalAveragePooling2D()(x)
    x = Dropout(0.3)(x)
    outputs = Dense(num_classes, activation="softmax")(x)

    model = Model(inputs=base_model.input, outputs=outputs)
    model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
    return model


def get_cnn_model():
    if os.path.exists(MODEL_PATH):
        return tf.keras.models.load_model(MODEL_PATH)
    return build_cnn_architecture()


def preprocess_food_image(pil_image: Image.Image) -> np.ndarray:
    img_rgb = pil_image.convert("RGB").resize((224, 224))
    img_array = np.array(img_rgb, dtype=np.float32)
    img_batch = np.expand_dims(img_array, axis=0)
    return preprocess_input(img_batch)


def predict_food_cnn(pil_image: Image.Image):
    model = get_cnn_model()
    processed_tensor = preprocess_food_image(pil_image)
    preds = model.predict(processed_tensor, verbose=0)[0]
    top_idx = int(np.argmax(preds))
    confidence = float(preds[top_idx])
    predicted_label = FOOD_CLASSES[top_idx]
    return predicted_label, confidence