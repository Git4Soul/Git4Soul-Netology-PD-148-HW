import pytest
import time
import os
from app.app import app


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def test_upscale_missing_file(client):
    """Проверка, что без файла возвращается 400"""
    response = client.post('/upscale')
    assert response.status_code == 400
    assert b'No image provided' in response.data


def test_get_processed_file_not_found(client):
    """Проверка, что несуществующий файл возвращает 404"""
    response = client.get('/processed/result:nonexistent')
    assert response.status_code == 404


def test_upscale_real_image_and_download(client):

    image_path = 'lama_300px.png'
    if not os.path.exists(image_path):
        pytest.fail(f"Файл {image_path} не найден в корне проекта. Тест невозможен.")

    with open(image_path, 'rb') as f:
        image_data = f.read()

    data = {
        'image': (open(image_path, 'rb'), 'lama_300px.png')
    }
    response = client.post('/upscale', data=data, content_type='multipart/form-data')

    assert response.status_code == 202
    json_data = response.get_json()
    assert 'task_id' in json_data
    task_id = json_data['task_id']

    max_attempts = 30
    file_url = None

    for attempt in range(max_attempts):
        status_response = client.get(f'/tasks/{task_id}')
        assert status_response.status_code == 200
        status_data = status_response.get_json()

        if status_data['status'] == 'SUCCESS':
            file_url = status_data['result']['file_url']
            break
        elif status_data['status'] == 'FAILURE':
            pytest.fail(f"Задача Celery упала с ошибкой: {status_data.get('error')}")

        time.sleep(1)

    if file_url is None:
        pytest.fail("Превышено время ожидания выполнения задачи Celery (30 секунд).")

    file_response = client.get(file_url)
    assert file_response.status_code == 200
    assert file_response.content_type == 'image/png'
    assert len(file_response.data) > len(image_data)

    with open('test_result.png', 'wb') as out_f:
        out_f.write(file_response.data)