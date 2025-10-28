import pytest

from src.utils import (filter_vacancies, get_top_vacancies,
                       get_vacancies_by_salary, sort_vacancies)
from src.vacancy import Vacancy


class TestUtils:
    """Тесты для вспомогательных функций"""

    @pytest.fixture
    def sample_vacancies(self):
        """Фикстура с примером списка вакансий"""
        return [
            Vacancy(
                title="Python Developer",
                url="https://hh.ru/vacancy/1",
                salary={"from": 100000, "to": 150000, "currency": "RUR"},
                description="Разработка на Python",
                requirements="Опыт работы с Python Django",
                company="Company A",
            ),
            Vacancy(
                title="Java Developer",
                url="https://hh.ru/vacancy/2",
                salary={"from": 120000, "to": 180000, "currency": "RUR"},
                description="Разработка на Java Spring",
                requirements="Опыт работы с Java",
                company="Company B",
            ),
            Vacancy(
                title="React Developer",
                url="https://hh.ru/vacancy/3",
                salary={"from": 80000, "to": 120000, "currency": "RUR"},
                description="Разработка на React",
                requirements="Опыт работы с React TypeScript",
                company="Company C",
            ),
        ]

    def test_filter_vacancies_with_keywords(self, sample_vacancies):
        """Тест фильтрации по ключевым словам"""
        # Фильтр по Python - должно найти только Python Developer
        python_vacancies = filter_vacancies(sample_vacancies, ["Python"])
        assert len(python_vacancies) == 1
        assert python_vacancies[0].title == "Python Developer"

        # Фильтр по Java - должно найти только Java Developer
        java_vacancies = filter_vacancies(sample_vacancies, ["Java"])
        assert len(java_vacancies) == 1
        assert java_vacancies[0].title == "Java Developer"

        # Фильтр по React - должно найти только React Developer
        react_vacancies = filter_vacancies(sample_vacancies, ["React"])
        assert len(react_vacancies) == 1
        assert react_vacancies[0].title == "React Developer"

        # Фильтр по Django - должно найти только Python Developer
        django_vacancies = filter_vacancies(sample_vacancies, ["Django"])
        assert len(django_vacancies) == 1
        assert django_vacancies[0].title == "Python Developer"

    def test_filter_vacancies_case_insensitive(self, sample_vacancies):
        """Тест регистронезависимой фильтрации"""
        vacancies = filter_vacancies(sample_vacancies, ["python"])
        assert len(vacancies) == 1
        assert vacancies[0].title == "Python Developer"

    def test_filter_vacancies_empty_keywords(self, sample_vacancies):
        """Тест фильтрации с пустыми ключевыми словами"""
        vacancies = filter_vacancies(sample_vacancies, [])
        assert len(vacancies) == 3

    def test_filter_vacancies_no_matches(self, sample_vacancies):
        """Тест фильтрации без совпадений"""
        vacancies = filter_vacancies(sample_vacancies, ["nonexistent"])
        assert vacancies == []

    def test_filter_vacancies_multiple_keywords(self, sample_vacancies):
        """Тест фильтрации по нескольким ключевым словам (логика ИЛИ)"""
        # Любое из ключевых слов должно быть в вакансии
        vacancies = filter_vacancies(sample_vacancies, ["Python", "Java"])
        assert len(vacancies) == 2  # Python Developer и Java Developer
        titles = [v.title for v in vacancies]
        assert "Python Developer" in titles
        assert "Java Developer" in titles

        # Если одно ключевое слово не найдено, но другое найдено - вакансия подходит
        vacancies2 = filter_vacancies(sample_vacancies, ["Python", "Nonexistent"])
        assert len(vacancies2) == 1
        assert vacancies2[0].title == "Python Developer"

    def test_get_vacancies_by_salary_range(self, sample_vacancies):
        """Тест фильтрации по диапазону зарплат"""
        # Диапазон 130000-170000
        # Python: avg=125000, Java: avg=150000, React: avg=100000
        ranged_vacancies = get_vacancies_by_salary(sample_vacancies, "130000-170000")
        assert len(ranged_vacancies) == 1  # Только Java (150k)
        assert ranged_vacancies[0].title == "Java Developer"

        # Диапазон 110000-140000
        ranged_vacancies2 = get_vacancies_by_salary(sample_vacancies, "110000-140000")
        assert len(ranged_vacancies2) == 1  # Только Python (125k)
        assert ranged_vacancies2[0].title == "Python Developer"

        # Диапазон 90000-110000
        ranged_vacancies3 = get_vacancies_by_salary(sample_vacancies, "90000-110000")
        assert len(ranged_vacancies3) == 1  # Только React (100k)
        assert ranged_vacancies3[0].title == "React Developer"

        # Диапазон 120000-160000
        ranged_vacancies4 = get_vacancies_by_salary(sample_vacancies, "120000-160000")
        assert len(ranged_vacancies4) == 2  # Python (125k) и Java (150k)
        titles = [v.title for v in ranged_vacancies4]
        assert "Python Developer" in titles
        assert "Java Developer" in titles

        # Все вакансии
        ranged_vacancies5 = get_vacancies_by_salary(sample_vacancies, "50000-200000")
        assert len(ranged_vacancies5) == 3

    def test_get_vacancies_by_salary_min_only(self, sample_vacancies):
        """Тест фильтрации только по минимальной зарплате"""
        # Минимальная зарплата 130000
        min_salary_vacancies = get_vacancies_by_salary(sample_vacancies, "130000")
        assert len(min_salary_vacancies) == 1  # Только Java (150k)
        assert min_salary_vacancies[0].title == "Java Developer"

        # Минимальная зарплата 90000
        min_salary_vacancies2 = get_vacancies_by_salary(sample_vacancies, "90000")
        assert len(min_salary_vacancies2) == 3  # Все вакансии

    def test_get_vacancies_by_salary_invalid_format(self, sample_vacancies):
        """Тест фильтрации с неверным форматом зарплаты"""
        vacancies = get_vacancies_by_salary(sample_vacancies, "invalid")
        assert len(vacancies) == 3  # Все вакансии возвращены

    def test_get_vacancies_by_salary_empty_range(self, sample_vacancies):
        """Тест фильтрации с пустым диапазоном"""
        vacancies = get_vacancies_by_salary(sample_vacancies, "")
        assert len(vacancies) == 3

    def test_sort_vacancies(self, sample_vacancies):
        """Тест сортировки вакансий"""
        sorted_vacancies = sort_vacancies(sample_vacancies)

        # Проверяем порядок: Java (150k), Python (125k), React (100k)
        assert sorted_vacancies[0].title == "Java Developer"
        assert sorted_vacancies[1].title == "Python Developer"
        assert sorted_vacancies[2].title == "React Developer"

        # Проверяем зарплаты в отсортированном порядке
        assert sorted_vacancies[0].avg_salary == 150000
        assert sorted_vacancies[1].avg_salary == 125000
        assert sorted_vacancies[2].avg_salary == 100000

    def test_get_top_vacancies(self, sample_vacancies):
        """Тест получения топ N вакансий"""
        # Топ 2 вакансии
        top_2 = get_top_vacancies(sample_vacancies, 2)
        assert len(top_2) == 2
        # Должны быть отсортированы по зарплате: Java (150k), Python (125k)
        assert top_2[0].title == "Java Developer"
        assert top_2[1].title == "Python Developer"

        # Топ 1 вакансия
        top_1 = get_top_vacancies(sample_vacancies, 1)
        assert len(top_1) == 1
        assert top_1[0].title == "Java Developer"

        # Топ больше чем есть вакансий
        top_10 = get_top_vacancies(sample_vacancies, 10)
        assert len(top_10) == 3

        # Топ 0 вакансий
        top_0 = get_top_vacancies(sample_vacancies, 0)
        assert top_0 == []

    def test_get_top_vacancies_empty_list(self):
        """Тест получения топ N из пустого списка"""
        vacancies = []
        top_vacancies = get_top_vacancies(vacancies, 5)
        assert top_vacancies == []
