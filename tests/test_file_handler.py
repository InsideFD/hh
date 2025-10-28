import json
import os
import tempfile

import pytest

from src.file_handler import JSONSaver
from src.vacancy import Vacancy


class TestJSONSaver:
    """Тесты для класса JSONSaver"""

    @pytest.fixture
    def sample_vacancy(self):
        """Фикстура с примером вакансии"""
        return Vacancy(
            title="Python Developer",
            url="https://hh.ru/vacancy/123",
            salary={"from": 100000, "to": 150000, "currency": "RUR", "gross": True},
            description="Разработка на Python",
            requirements="Python Django Flask",
            company="Tech Corp",
        )

    @pytest.fixture
    def java_vacancy(self):
        """Фикстура с Java вакансией"""
        return Vacancy(
            title="Java Developer",
            url="https://hh.ru/vacancy/124",
            salary={"from": 120000, "to": 180000, "currency": "RUR", "gross": True},
            description="Разработка на Java",
            requirements="Java Spring Hibernate",
            company="Enterprise Corp",
        )

    @pytest.fixture
    def react_vacancy(self):
        """Фикстура с React вакансией"""
        return Vacancy(
            title="React Developer",
            url="https://hh.ru/vacancy/125",
            salary={"from": 80000, "to": 120000, "currency": "RUR", "gross": True},
            description="Разработка на React",
            requirements="React TypeScript HTML CSS",
            company="Web Corp",
        )

    @pytest.fixture
    def temp_file(self):
        """Фикстура для временного файла"""
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            f.write("[]")
        yield f.name
        os.unlink(f.name)

    def test_add_vacancy(self, temp_file, sample_vacancy):
        """Тест добавления вакансии"""
        saver = JSONSaver(temp_file)
        saver.add_vacancy(sample_vacancy)

        with open(temp_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert len(data) == 1
        assert data[0]["title"] == "Python Developer"
        assert data[0]["company"] == "Tech Corp"

    def test_add_duplicate_vacancy(self, temp_file, sample_vacancy):
        """Тест предотвращения добавления дубликатов"""
        saver = JSONSaver(temp_file)
        saver.add_vacancy(sample_vacancy)
        saver.add_vacancy(sample_vacancy)  # Дубликат

        with open(temp_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert len(data) == 1  # Дубликат не добавлен

    def test_add_multiple_vacancies(
        self, temp_file, sample_vacancy, java_vacancy, react_vacancy
    ):
        """Тест добавления нескольких вакансий"""
        saver = JSONSaver(temp_file)
        saver.add_vacancy(sample_vacancy)
        saver.add_vacancy(java_vacancy)
        saver.add_vacancy(react_vacancy)

        with open(temp_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert len(data) == 3
        titles = [v["title"] for v in data]
        assert "Python Developer" in titles
        assert "Java Developer" in titles
        assert "React Developer" in titles

    def test_get_vacancies_empty(self, temp_file):
        """Тест получения вакансий из пустого файла"""
        saver = JSONSaver(temp_file)
        vacancies = saver.get_vacancies()

        assert vacancies == []

    def test_get_vacancies_with_data(self, temp_file, sample_vacancy, java_vacancy):
        """Тест получения вакансий с данными"""
        saver = JSONSaver(temp_file)
        saver.add_vacancy(sample_vacancy)
        saver.add_vacancy(java_vacancy)

        vacancies = saver.get_vacancies()

        assert len(vacancies) == 2
        assert isinstance(vacancies[0], Vacancy)
        assert vacancies[0].title == "Python Developer"
        assert vacancies[1].title == "Java Developer"

    def test_get_vacancies_with_keyword_filter(
        self, temp_file, sample_vacancy, java_vacancy, react_vacancy
    ):
        """Тест фильтрации по ключевому слову"""
        saver = JSONSaver(temp_file)
        saver.add_vacancy(sample_vacancy)
        saver.add_vacancy(java_vacancy)
        saver.add_vacancy(react_vacancy)

        # Фильтр по Python
        python_vacancies = saver.get_vacancies({"keyword": "Python"})
        assert len(python_vacancies) == 1
        assert python_vacancies[0].title == "Python Developer"

        # Фильтр по Java
        java_vacancies = saver.get_vacancies({"keyword": "Java"})
        assert len(java_vacancies) == 1
        assert java_vacancies[0].title == "Java Developer"

        # Фильтр по React
        react_vacancies = saver.get_vacancies({"keyword": "React"})
        assert len(react_vacancies) == 1
        assert react_vacancies[0].title == "React Developer"

        # Фильтр по Django (должен найти Python)
        django_vacancies = saver.get_vacancies({"keyword": "Django"})
        assert len(django_vacancies) == 1
        assert django_vacancies[0].title == "Python Developer"

        # Фильтр по несуществующему слову
        no_vacancies = saver.get_vacancies({"keyword": "nonexistent"})
        assert no_vacancies == []

    def test_get_vacancies_with_salary_filter(
        self, temp_file, sample_vacancy, java_vacancy, react_vacancy
    ):
        """Тест фильтрации по зарплате"""
        saver = JSONSaver(temp_file)
        saver.add_vacancy(sample_vacancy)  # avg=125000
        saver.add_vacancy(java_vacancy)  # avg=150000
        saver.add_vacancy(react_vacancy)  # avg=100000

        print("\n=== ТЕСТ 1: salary_max 110000 ===")
        # Должен найти только React (100k)
        low_salary_vacancies = saver.get_vacancies({"salary_max": 110000})
        print(f"Результат: {[v.title for v in low_salary_vacancies]}")
        assert len(low_salary_vacancies) == 1
        assert low_salary_vacancies[0].title == "React Developer"

        print("\n=== ТЕСТ 2: salary_min 130000 ===")
        # Должен найти только Java (150k)
        high_salary_vacancies = saver.get_vacancies({"salary_min": 130000})
        print(f"Результат: {[v.title for v in high_salary_vacancies]}")
        assert len(high_salary_vacancies) == 1
        assert high_salary_vacancies[0].title == "Java Developer"

        print("\n=== ТЕСТ 3: диапазон 120000-140000 ===")
        # Должен найти только Python (125k)
        mid_salary_vacancies = saver.get_vacancies(
            {"salary_min": 120000, "salary_max": 140000}
        )
        print(f"Результат: {[v.title for v in mid_salary_vacancies]}")
        assert len(mid_salary_vacancies) == 1
        assert mid_salary_vacancies[0].title == "Python Developer"

        print("\n=== ТЕСТ 4: salary_min 90000 ===")
        # Все вакансии
        all_vacancies = saver.get_vacancies({"salary_min": 90000})
        print(f"Результат: {[v.title for v in all_vacancies]}")
        assert len(all_vacancies) == 3

    def test_get_vacancies_with_combined_filters(
        self, temp_file, sample_vacancy, java_vacancy, react_vacancy
    ):
        """Тест комбинированной фильтрации"""
        saver = JSONSaver(temp_file)
        saver.add_vacancy(sample_vacancy)
        saver.add_vacancy(java_vacancy)
        saver.add_vacancy(react_vacancy)

        print("\n=== ТЕСТ 1: Python + salary_min 120000 ===")
        # Должен найти Python (125k)
        python_high_salary = saver.get_vacancies(
            {"keyword": "Python", "salary_min": 120000}
        )
        print(f"Результат: {[v.title for v in python_high_salary]}")
        assert len(python_high_salary) == 1
        assert python_high_salary[0].title == "Python Developer"

        print("\n=== ТЕСТ 2: Java + salary_max 110000 ===")
        # НЕТ РЕЗУЛЬТАТОВ (Java 150k > 110k)
        java_low_salary = saver.get_vacancies({"keyword": "Java", "salary_max": 110000})
        print(f"Результат: {[v.title for v in java_low_salary]}")
        assert len(java_low_salary) == 0

        print("\n=== ТЕСТ 3: React + salary_min 90000 ===")
        # Должен найти React (100k)
        react_medium_salary = saver.get_vacancies(
            {"keyword": "React", "salary_min": 90000}
        )
        print(f"Результат: {[v.title for v in react_medium_salary]}")
        assert len(react_medium_salary) == 1
        assert react_medium_salary[0].title == "React Developer"

        print("\n=== ТЕСТ 4: Java + salary_max 140000 ===")
        # НЕТ РЕЗУЛЬТАТОВ (Java 150k > 140k)
        java_medium_salary = saver.get_vacancies(
            {"keyword": "Java", "salary_max": 140000}
        )
        print(f"Результат: {[v.title for v in java_medium_salary]}")
        assert len(java_medium_salary) == 0

    def test_vacancy_salary_calculation(
        self, sample_vacancy, java_vacancy, react_vacancy
    ):
        """Тест расчета средней зарплаты"""
        # Python: (100000 + 150000) / 2 = 125000
        assert sample_vacancy.avg_salary == 125000

        # Java: (120000 + 180000) / 2 = 150000
        assert java_vacancy.avg_salary == 150000

        # React: (80000 + 120000) / 2 = 100000
        assert react_vacancy.avg_salary == 100000

    def test_delete_vacancy(self, temp_file, sample_vacancy, java_vacancy):
        """Тест удаления вакансии"""
        saver = JSONSaver(temp_file)
        saver.add_vacancy(sample_vacancy)
        saver.add_vacancy(java_vacancy)

        # Удаляем одну вакансию
        saver.delete_vacancy(sample_vacancy)

        with open(temp_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert len(data) == 1
        assert data[0]["title"] == "Java Developer"

    def test_delete_nonexistent_vacancy(self, temp_file, sample_vacancy, java_vacancy):
        """Тест удаления несуществующей вакансии"""
        saver = JSONSaver(temp_file)
        saver.add_vacancy(sample_vacancy)

        # Пытаемся удалить вакансию, которой нет в файле
        saver.delete_vacancy(java_vacancy)

        with open(temp_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert len(data) == 1  # Данные не изменились

    def test_read_vacancies_file_not_exists(self):
        """Тест чтения несуществующего файла"""
        saver = JSONSaver("nonexistent.json")
        vacancies = saver._read_vacancies()

        assert vacancies == []

    def test_read_vacancies_invalid_json(self):
        """Тест чтения некорректного JSON"""
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            f.write("invalid json")
        temp_file = f.name

        saver = JSONSaver(temp_file)
        vacancies = saver._read_vacancies()

        assert vacancies == []
        os.unlink(temp_file)
