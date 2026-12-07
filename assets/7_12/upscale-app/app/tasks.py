import base64
from .celery_app import celery_app
from .upscale import upscale_image
from .config import redis_client, config

@celery_app.task(bind=True)
def upscale_task(self, image_bytes_base64: str):
    image_bytes = base64.b64decode(image_bytes_base64)
    result_bytes = upscale_image(image_bytes)

    result_key = f"result:{self.request.id}"
    redis_client.setex(result_key, config.TASK_TTL, result_bytes)

    return {"file_key": result_key}