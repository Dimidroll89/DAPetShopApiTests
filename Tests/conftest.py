import sys
import os
import requests
import pytest

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

BASE_URL = "https://petstore.swagger.rv-school.ru/api/v3"

@pytest.fixture(scope="function")
def create_pet():
    """Фикстура для создания нового питомца"""
    payload = {"id": 1,
                "name": "Buddy",
                "status": "available"
               }

    response = requests.post(url=f"{BASE_URL}/pet", json=payload)
    assert response.status_code == 200, "код ответа не совпал с ожидаемым"
    return response.json()


@pytest.fixture
def create_order():
    payload = {
        "id": 2,
        "petId": 1,
        "quantity": 1,
        "status": "placed",
        "complete": False,
    }
    response = requests.post(url=f"{BASE_URL}/store/order", json=payload)
    assert response.status_code == 200, "Не удалось создать заказ в фикстуре"
    yield response.json()
    # После теста убираем заказ (если тест его уже удалил - сервер просто ответит 404)
    requests.delete(url=f"{BASE_URL}/store/order/{payload['id']}")


@pytest.fixture
def delete_store_with_status():
    yield
    requests.delete(url=f"{BASE_URL}/store/order/8989")