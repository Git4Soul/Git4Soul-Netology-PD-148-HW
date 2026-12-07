from flask import Flask, request, jsonify, send_file
from celery.result import AsyncResult
from .celery_app import celery_app
from .tasks import upscale_task
from .config import redis_client, config
import base64
import io

app = Flask(__name__)

@app.route("/upscale", methods=["POST"])
def upscale():
    if "image" not in request.files:
        return jsonify({"error": "No image provided"}), 400

    file = request.files["image"]
    image_bytes = file.read()

    if not image_bytes:
        return jsonify({"error": "Empty file"}), 400

    image_base64 = base64.b64encode(image_bytes).decode("utf-8")
    task = upscale_task.delay(image_base64)

    return jsonify({"task_id": task.id}), 202

@app.route("/tasks/<task_id>", methods=["GET"])
def get_task_status(task_id):
    task = AsyncResult(task_id, app=celery_app)

    if task.state == "PENDING":
        response = {"status": "PENDING", "result": None}
    elif task.state == "SUCCESS":
        result = task.result
        file_key = result.get("file_key")
        response = {
            "status": "SUCCESS",
            "result": {
                "file_url": f"/processed/{file_key}"
            }
        }
    elif task.state == "FAILURE":
        response = {"status": "FAILURE", "error": str(task.info)}
    else:
        response = {"status": task.state, "result": None}

    return jsonify(response)

@app.route("/processed/<path:file_key>", methods=["GET"])
def get_processed_file(file_key):
    data = redis_client.get(file_key)
    if data is None:
        return jsonify({"error": "File not found"}), 404

    return send_file(
        io.BytesIO(data),
        mimetype="image/png",
        as_attachment=False,
        download_name=f"{file_key.split(':')[-1]}.png",
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.FLASK_PORT, debug=True)