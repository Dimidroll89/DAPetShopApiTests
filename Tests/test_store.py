import allure
import jsonschema
import pytest
import requests

from .schemas.store_schema import ORDER_SCHEMA, INVENTORY_SCHEMA

BASE_URL = "https://petstore.swagger.rv-school.ru/api/v3"


@allure.feature("Store")
class TestStore:
    @allure.title("Размещение заказа")
    def test_place_order(self):
        with allure.step("Подготовка данных для создания заказа"):
            payload = {
                "id": 1,
                "petId": 1,
                "quantity": 1,
                "status": "placed",
                "complete": True,
            }

        with allure.step("Отправка запроса на создание заказа"):
            response = requests.post(url=f"{BASE_URL}/store/order", json=payload)
            response_json = response.json()

        with allure.step("Проверка статуса ответа и валидация JSON-схемы"):
            assert response.status_code == 200, "Код ответа не совпал с ожидаемым"
            jsonschema.validate(response_json, ORDER_SCHEMA)

        with allure.step("Проверка параметров заказа в ответе"):
            for key in ("id", "petId", "quantity", "status", "complete"):
                assert response_json[key] == payload[key], f"Поле {key} не совпадает с ожидаемым"

    @allure.title("Получение информации о заказе по ID")
    def test_get_order_by_id(self, create_order):
        with allure.step("Отправка запроса на получение заказа по ID"):
            response = requests.get(url=f"{BASE_URL}/store/order/{create_order['id']}")

        with allure.step("Проверка статуса ответа и данных заказа"):
            assert response.status_code == 200, "Код ответа не совпал с ожидаемым"
            assert response.json()["id"] == create_order["id"], "id заказа не совпадает"

    @allure.title("Удаление заказа по ID")
    def test_delete_order_by_id(self, create_order):
        order_id = create_order["id"]

        with allure.step("Отправка запроса на удаление заказа"):
            response = requests.delete(url=f"{BASE_URL}/store/order/{order_id}")

        with allure.step("Проверка статуса ответа"):
            assert response.status_code == 200, "Код ответа не совпал с ожидаемым"

        with allure.step("Проверка, что заказ больше не находится"):
            get_response = requests.get(url=f"{BASE_URL}/store/order/{order_id}")
            assert get_response.status_code == 404, "Заказ всё ещё существует"

    @allure.title("Попытка получить информацию о несуществующем заказе")
    def test_get_nonexistent_order(self):
        with allure.step("Отправка запроса на получение несуществующего заказа"):
            response = requests.get(url=f"{BASE_URL}/store/order/9999")

        with allure.step("Проверка статуса ответа"):
            assert response.status_code == 404, "Код ответа не совпал с ожидаемым"

        with allure.step("Проверка текстового содержимого ответа"):
            assert response.text == "Order not found", "Текст ответа не совпал с ожидаемым"

    @allure.title("Получение инвентаря магазина")
    def test_get_inventory(self):
        with allure.step("Отправка запроса на получение инвентаря"):
            response = requests.get(url=f"{BASE_URL}/store/inventory")

        with allure.step("Проверка статуса ответа и формата данных"):
            assert response.status_code == 200, "Код ответа не совпал с ожидаемым"
            jsonschema.validate(response.json(), INVENTORY_SCHEMA)


    @allure.title("Размещение заказа со статусом {status}")
    @pytest.mark.parametrize("status, expected_status_code", [
                            ("placed", 200),
                            ("approved", 200),
                            ("delivered", 200),
                            ("unknown", 400)
                            ])
    def test_place_order(self, delete_store_with_status, status, expected_status_code):
        with allure.step("Подготовка данных для создания заказа"):
            payload = {
                "id": 8989,
                "petId": 1,
                "quantity": 1,
                "status": status,
                "complete": True,
            }

        with allure.step("Отправка запроса на создание заказа"):
            response = requests.post(url=f"{BASE_URL}/store/order", json=payload)

        with allure.step("Проверка статуса ответа и валидация JSON-схемы"):
            assert response.status_code == expected_status_code, "Код ответа не совпал с ожидаемым"
            if expected_status_code == 200:
                response_json = response.json()
                jsonschema.validate(response_json, ORDER_SCHEMA)
                assert response_json['status'] == payload["status"], "Статус не совпал с ожидаемым"


