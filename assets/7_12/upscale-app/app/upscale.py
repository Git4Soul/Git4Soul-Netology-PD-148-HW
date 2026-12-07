import cv2
from cv2 import dnn_superres
from functools import lru_cache
import numpy as np

MODEL_PATH = "EDSR_x2.pb"

@lru_cache(maxsize=1)
def get_scaler():
    scaler = dnn_superres.DnnSuperResImpl_create()
    scaler.readModel(MODEL_PATH)
    scaler.setModel("edsr", 2)
    return scaler

def upscale_image(image_bytes: bytes) -> bytes:
    np_arr = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Не удалось декодировать изображение")

    scaler = get_scaler()
    result = scaler.upsample(image)

    _, encoded = cv2.imencode('.png', result)
    return encoded.tobytes()