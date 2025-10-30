from abc import ABC, abstractmethod
from typing import Any, Dict, List

import requests


class VacancyAPI(ABC):
    """Абстрактный класс для работы с API сервисов вакансий"""

    @abstractmethod
    def get_vacancies(self, search_query: str) -> List[Dict[str, Any]]:
        """Получить вакансии по поисковому запросу"""
        pass


class HeadHunterAPI(VacancyAPI):
    """Класс для работы с API HeadHunter"""

    def __init__(self):
        self._base_url = "https://api.hh.ru/vacancies"
        self._headers = {"User-Agent": "HH-User-Agent"}

    def _connect_to_api(self, params: Dict[str, Any]) -> requests.Response:
        """Приватный метод для подключения к API"""
        response = requests.get(self._base_url, headers=self._headers, params=params)
        response.raise_for_status()  # Проверка статус-кода
        return response

    def get_vacancies(
        self, search_query: str, per_page: int = 100
    ) -> List[Dict[str, Any]]:
        """Получить вакансии по поисковому запросу"""
        vacancies = []
        params = {
            "text": search_query,
            "page": 0,
            "per_page": per_page,
            "area": 113,  # Россия
        }

        # Получаем данные с нескольких страниц (максимум 20 страниц)
        for page in range(5):  # Ограничим 5 страницами для примера
            params["page"] = page
            try:
                response = self._connect_to_api(params)
                data = response.json()
                vacancies.extend(data.get("items", []))

                # Если это последняя страница, выходим
                if page >= data.get("pages", 0) - 1:
                    break

            except requests.RequestException as e:
                print(f"Ошибка при получении данных со страницы {page}: {e}")
                break

        return vacancies
