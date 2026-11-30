import requests

BASE_URL = "http://localhost:8080"


def print_separator(title):
    print(f"\n{'=' * 10} {title} {'=' * 10}")


if __name__ == "__main__":
    user_name_1 = "tuser1"
    user_name_2 = "tuser2"

    print_separator("Тест гостя")

    resp = requests.post(f"{BASE_URL}/user", json={"username": user_name_1, "password": "pass1"})
    print(f"Создание пользователя: {resp.status_code} (ожидаем 200)")
    user1_id = resp.json()['id']

    resp = requests.get(f"{BASE_URL}/user/{user1_id}")
    print(f"Получение пользователя: {resp.status_code} (ожидаем 200)")

    resp = requests.post(f"{BASE_URL}/advertisement", json={"title": "Гостевое", "price": 111})
    print(f"Создание объявления без токена: {resp.status_code} (ожидаем 401)")


    print_separator("Тест пользователя")

    resp = requests.post(f"{BASE_URL}/login", json={"username": user_name_1, "password": "pass1"})
    token1 = resp.json()['token']
    headers1 = {"x-token": token1}

    resp = requests.post(f"{BASE_URL}/advertisement", json={"title": "Мое объявление", "price": 333}, headers=headers1)
    print(f"Создание объявления с токеном: {resp.status_code} (ожидаем 200)")
    ad1_id = resp.json()['id']

    resp = requests.patch(f"{BASE_URL}/advertisement/{ad1_id}", json={"title": "Обновленное"}, headers=headers1)
    print(f"Обновление своего объявления: {resp.status_code} (ожидаем 200)")


    resp = requests.post(f"{BASE_URL}/user", json={"username": user_name_2, "password": "pass2"})
    user2_id = resp.json()['id']

    resp = requests.post(f"{BASE_URL}/login", json={"username": user_name_2, "password": "pass2"})
    headers2 = {"x-token": resp.json()['token']}
    resp = requests.post(f"{BASE_URL}/advertisement", json={"title": "Чужое объявление", "price": 555},
                         headers=headers2)
    ad2_id = resp.json()['id']

    resp = requests.patch(f"{BASE_URL}/advertisement/{ad2_id}", json={"title": "Взлом"}, headers=headers1)
    print(f"Обновление чужого объявления: {resp.status_code} (ожидаем 403)")

    resp = requests.delete(f"{BASE_URL}/advertisement/{ad2_id}", headers=headers1)
    print(f"Удаление чужого объявления: {resp.status_code} (ожидаем 403)")


    print_separator("Тест админа")

    resp = requests.post(f"{BASE_URL}/login", json={"username": "admin", "password": "admin"})
    admin_headers = {"x-token": resp.json()['token']}

    resp = requests.delete(f"{BASE_URL}/advertisement/{ad1_id}", headers=admin_headers)
    print(f"Удаление чужого объявления: {resp.status_code} (ожидаем 200)")

    resp = requests.patch(f"{BASE_URL}/user/{user2_id}", json={"password": "new_pass"}, headers=admin_headers)
    print(f"Изменение пароля другого пользователя: {resp.status_code} (ожидаем 200)")

    resp = requests.delete(f"{BASE_URL}/user/{user2_id}", headers=admin_headers)
    print(f"Удаление пользователя: {resp.status_code} (ожидаем 200)")

    print("\nТесты проведены!")