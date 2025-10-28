import pytest

from src.vacancy import Vacancy


@pytest.fixture
def sample_vacancy_data():
    """Общая фикстура с данными вакансии"""
    return {
        "name": "Test Developer",
        "alternate_url": "https://hh.ru/vacancy/999",
        "salary": {"from": 100000, "to": 150000, "currency": "RUR"},
        "snippet": {
            "requirement": "Test requirements",
            "responsibility": "Test responsibilities",
        },
        "employer": {"name": "Test Company"},
    }
