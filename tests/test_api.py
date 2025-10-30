from unittest.mock import Mock, patch

import pytest
import requests

from src.api import HeadHunterAPI


class TestHeadHunterAPI:
    """Тесты для класса HeadHunterAPI"""

    @pytest.fixture
    def hh_api(self):
        """Фикстура для создания экземпляра API"""
        return HeadHunterAPI()

    @pytest.fixture
    def mock_vacancies_data(self):
        """Фикстура с mock-данными вакансий"""
        return {
            "items": [
                {
                    "name": "Python Developer",
                    "alternate_url": "https://hh.ru/vacancy/123",
                    "salary": {"from": 100000, "to": 150000, "currency": "RUR"},
                    "snippet": {
                        "requirement": "Опыт работы 3 года",
                        "responsibility": "Разработка backend",
                    },
                    "employer": {"name": "Test Company"},
                }
            ],
            "pages": 2,
        }

    def test_init(self, hh_api):
        """Тест инициализации API"""
        assert hh_api._base_url == "https://api.hh.ru/vacancies"
        assert hh_api._headers == {"User-Agent": "HH-User-Agent"}

    @patch("src.api.requests.get")
    def test_connect_to_api_success(self, mock_get, hh_api):
        """Тест успешного подключения к API"""
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        params = {"text": "python", "page": 0}
        response = hh_api._connect_to_api(params)

        mock_get.assert_called_once_with(
            hh_api._base_url, headers=hh_api._headers, params=params
        )
        assert response == mock_response

    @patch("src.api.requests.get")
    def test_connect_to_api_failure(self, mock_get, hh_api):
        """Тест неудачного подключения к API"""
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.RequestException(
            "Connection error"
        )
        mock_get.return_value = mock_response

        with pytest.raises(requests.RequestException):
            hh_api._connect_to_api({"text": "python"})

    @patch("src.api.HeadHunterAPI._connect_to_api")
    def test_get_vacancies_success(self, mock_connect, hh_api, mock_vacancies_data):
        """Тест успешного получения вакансий"""
        # Mock responses
        mock_response1 = Mock()
        mock_response1.json.return_value = mock_vacancies_data

        mock_response2 = Mock()
        mock_response2.json.return_value = {"items": [], "pages": 2}

        mock_connect.side_effect = [mock_response1, mock_response2]

        vacancies = hh_api.get_vacancies("python", per_page=10)

        assert len(vacancies) == 1
        assert vacancies[0]["name"] == "Python Developer"
        assert mock_connect.call_count == 2

    @patch("src.api.HeadHunterAPI._connect_to_api")
    def test_get_vacancies_empty_response(self, mock_connect, hh_api):
        """Тест получения пустого ответа"""
        mock_response = Mock()
        mock_response.json.return_value = {"items": [], "pages": 0}
        mock_connect.return_value = mock_response

        vacancies = hh_api.get_vacancies("nonexistent")

        assert vacancies == []

    @patch("src.api.HeadHunterAPI._connect_to_api")
    def test_get_vacancies_request_exception(self, mock_connect, hh_api):
        """Тест обработки исключения при запросе"""
        mock_connect.side_effect = requests.RequestException("API error")

        vacancies = hh_api.get_vacancies("python")

        assert vacancies == []
