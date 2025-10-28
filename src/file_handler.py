import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List

from .vacancy import Vacancy


class FileHandler(ABC):
    """Абстрактный класс для работы с файлами"""

    @abstractmethod
    def add_vacancy(self, vacancy: Vacancy) -> None:
        """Добавить вакансию в файл"""
        pass

    @abstractmethod
    def get_vacancies(self, criteria: Dict[str, Any] = None) -> List[Vacancy]:
        """Получить вакансии по критериям"""
        pass

    @abstractmethod
    def delete_vacancy(self, vacancy: Vacancy) -> None:
        """Удалить вакансию из файла"""
        pass


class JSONSaver(FileHandler):
    """Класс для сохранения вакансий в JSON-файл"""

    def __init__(self, filename: str = "vacancies.json"):
        self._filename = filename
        self._ensure_file_exists()

    def _ensure_file_exists(self) -> None:
        """Создать файл, если он не существует"""
        Path(self._filename).touch(exist_ok=True)

    def _read_vacancies(self) -> List[Dict[str, Any]]:
        """Прочитать вакансии из файла"""
        try:
            with open(self._filename, "r", encoding="utf-8") as file:
                content = file.read()
                if not content:
                    return []
                return json.loads(content)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _write_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """Записать вакансии в файл"""
        with open(self._filename, "w", encoding="utf-8") as file:
            json.dump(vacancies, file, ensure_ascii=False, indent=2)

    def _is_duplicate(
        self, new_vacancy: Vacancy, existing_vacancies: List[Dict[str, Any]]
    ) -> bool:
        """Проверить, является ли вакансия дубликатом"""
        new_dict = new_vacancy.to_dict()
        for existing in existing_vacancies:
            if (
                existing.get("title") == new_dict["title"]
                and existing.get("company") == new_dict["company"]
                and existing.get("url") == new_dict["url"]
            ):
                return True
        return False

    def add_vacancy(self, vacancy: Vacancy) -> None:
        """Добавить вакансию в файл"""
        vacancies_data = self._read_vacancies()

        # Проверка на дубликат
        if not self._is_duplicate(vacancy, vacancies_data):
            vacancies_data.append(vacancy.to_dict())
            self._write_vacancies(vacancies_data)

    def add_vacancies(self, vacancies: List[Vacancy]) -> None:
        """Добавить список вакансий в файл"""
        for vacancy in vacancies:
            self.add_vacancy(vacancy)

    def get_vacancies(self, criteria: Dict[str, Any] = None) -> List[Vacancy]:
        """Получить вакансии по критериям"""
        vacancies_data = self._read_vacancies()
        vacancies = [Vacancy.from_dict(data) for data in vacancies_data]

        if not criteria:
            return vacancies

        filtered_vacancies = []

        for vacancy in vacancies:
            match = True

            # ДЕБАГ: выводим информацию о вакансии
            # print(f"Проверяем вакансию: {vacancy.title}, зарплата: {vacancy.avg_salary}")

            # Проверяем КАЖДЫЙ критерий
            for key, value in criteria.items():
                if key == "salary_min":
                    # Зарплата должна быть >= минимальной
                    if vacancy.avg_salary < value:
                        match = False
                        # print(f"  Не прошла salary_min: {vacancy.avg_salary} < {value}")
                        break
                elif key == "salary_max":
                    # Зарплата должна быть <= максимальной
                    if vacancy.avg_salary > value:
                        match = False
                        # print(f"  Не прошла salary_max: {vacancy.avg_salary} > {value}")
                        break
                elif key == "keyword":
                    # Ключевое слово должно быть в тексте
                    keyword_lower = value.lower()
                    vacancy_text = f"{vacancy.title} {vacancy.description} {vacancy.requirements}".lower()
                    words_in_text = vacancy_text.split()
                    if keyword_lower not in words_in_text:
                        match = False
                        # print(f"  Не прошла keyword: '{keyword_lower}' не найден")
                        break

            if match:
                filtered_vacancies.append(vacancy)
                # print(f"  Вакансия прошла все фильтры")

        return filtered_vacancies

    def delete_vacancy(self, vacancy: Vacancy) -> None:
        """Удалить вакансию из файла"""
        vacancies_data = self._read_vacancies()
        vacancy_dict = vacancy.to_dict()

        # Удаляем вакансию, если она существует
        vacancies_data = [v for v in vacancies_data if v != vacancy_dict]
        self._write_vacancies(vacancies_data)
