import pytest

from src.vacancy import Vacancy


class TestVacancy:
    """Тесты для класса Vacancy"""

    @pytest.fixture
    def sample_vacancy(self):
        """Фикстура с примером вакансии"""
        return Vacancy(
            title="Python Developer",
            url="https://hh.ru/vacancy/123",
            salary={"from": 100000, "to": 150000, "currency": "RUR", "gross": True},
            description="Разработка backend приложений",
            requirements="Опыт работы 3+ года, Python, Django",
            company="Tech Corp",
        )

    @pytest.fixture
    def vacancy_no_salary(self):
        """Фикстура с вакансией без зарплаты"""
        return Vacancy(
            title="Intern",
            url="https://hh.ru/vacancy/124",
            salary=None,
            description="Стажировка",
            requirements="Без опыта",
            company="Startup Inc",
        )

    @pytest.fixture
    def vacancy_high_salary(self):
        """Фикстура с вакансией с высокой зарплатой"""
        return Vacancy(
            title="Senior Python Developer",
            url="https://hh.ru/vacancy/125",
            salary={"from": 200000, "to": 300000, "currency": "RUR", "gross": True},
            description="Разработка высоконагруженных систем",
            requirements="Опыт 5+ лет, Python, asyncio",
            company="Big Tech",
        )

    def test_vacancy_creation(self, sample_vacancy):
        """Тест создания вакансии с корректными данными"""
        assert sample_vacancy.title == "Python Developer"
        assert sample_vacancy.url == "https://hh.ru/vacancy/123"
        assert sample_vacancy.company == "Tech Corp"
        assert sample_vacancy.description == "Разработка backend приложений"

    def test_salary_validation(self, sample_vacancy, vacancy_no_salary):
        """Тест валидации зарплаты"""
        assert sample_vacancy.salary["from"] == 100000
        assert sample_vacancy.salary["to"] == 150000
        assert sample_vacancy.salary["currency"] == "RUR"

        assert vacancy_no_salary.salary["from"] == 0
        assert vacancy_no_salary.salary["to"] == 0
        assert vacancy_no_salary.salary["currency"] == "Не указана"

    def test_avg_salary_calculation(
        self, sample_vacancy, vacancy_no_salary, vacancy_high_salary
    ):
        """Тест расчета средней зарплаты"""
        assert sample_vacancy.avg_salary == 125000  # (100000 + 150000) / 2
        assert vacancy_no_salary.avg_salary == 0
        assert vacancy_high_salary.avg_salary == 250000  # (200000 + 300000) / 2

    def test_avg_salary_only_from(self):
        """Тест расчета средней зарплаты когда указана только нижняя граница"""
        vacancy = Vacancy(
            title="Developer",
            url="https://test.com",
            salary={"from": 100000, "currency": "RUR"},
            description="Test",
            requirements="Test",
            company="Test",
        )
        assert vacancy.avg_salary == 100000

    def test_avg_salary_only_to(self):
        """Тест расчета средней зарплаты когда указана только верхняя граница"""
        vacancy = Vacancy(
            title="Developer",
            url="https://test.com",
            salary={"to": 150000, "currency": "RUR"},
            description="Test",
            requirements="Test",
            company="Test",
        )
        assert vacancy.avg_salary == 150000

    def test_comparison_operators(
        self, sample_vacancy, vacancy_no_salary, vacancy_high_salary
    ):
        """Тест операторов сравнения"""
        # Меньше
        assert sample_vacancy < vacancy_high_salary
        assert vacancy_no_salary < sample_vacancy

        # Больше
        assert vacancy_high_salary > sample_vacancy
        assert sample_vacancy > vacancy_no_salary

        # Меньше или равно
        assert sample_vacancy <= vacancy_high_salary
        assert vacancy_no_salary <= sample_vacancy

        # Больше или равно
        assert vacancy_high_salary >= sample_vacancy
        assert sample_vacancy >= vacancy_no_salary

    def test_equality(self, sample_vacancy):
        """Тест оператора равенства"""
        same_salary_vacancy = Vacancy(
            title="Other Developer",
            url="https://test.com",
            salary={"from": 100000, "to": 150000, "currency": "RUR"},
            description="Other",
            requirements="Other",
            company="Other",
        )

        assert sample_vacancy == same_salary_vacancy
        assert not sample_vacancy == "not a vacancy"

    def test_inequality_different_salaries(self, sample_vacancy, vacancy_high_salary):
        """Тест неравенства при разных зарплатах"""
        assert sample_vacancy != vacancy_high_salary

    def test_to_dict_method(self, sample_vacancy):
        """Тест преобразования в словарь"""
        vacancy_dict = sample_vacancy.to_dict()

        assert vacancy_dict["title"] == "Python Developer"
        assert vacancy_dict["url"] == "https://hh.ru/vacancy/123"
        assert vacancy_dict["company"] == "Tech Corp"
        assert vacancy_dict["salary"]["from"] == 100000
        assert vacancy_dict["salary"]["to"] == 150000

    def test_from_dict_method(self, sample_vacancy):
        """Тест создания из словаря"""
        vacancy_dict = sample_vacancy.to_dict()
        new_vacancy = Vacancy.from_dict(vacancy_dict)

        assert new_vacancy.title == sample_vacancy.title
        assert new_vacancy.url == sample_vacancy.url
        assert new_vacancy.company == sample_vacancy.company
        assert new_vacancy.salary["from"] == sample_vacancy.salary["from"]

    def test_str_representation(self, sample_vacancy, vacancy_no_salary):
        """Тест строкового представления"""
        str_repr = str(sample_vacancy)
        assert "Python Developer" in str_repr
        assert "Tech Corp" in str_repr
        assert "125000" in str_repr

        no_salary_str = str(vacancy_no_salary)
        assert "Зарплата не указана" in no_salary_str

    def test_invalid_data_validation(self):
        """Тест валидации некорректных данных"""
        vacancy = Vacancy(
            title="",  # Пустое название
            url="invalid_url",  # Невалидный URL
            salary={},
            description="",
            requirements="",
            company="",
        )

        assert vacancy.title == "Название не указано"
        assert vacancy.url == "URL не указан"
        assert vacancy.description == "Описание не указано"
        assert vacancy.requirements == "Требования не указаны"
        assert vacancy.company == "Компания не указана"

    def test_cast_to_object_list(self):
        """Тест преобразования списка словарей в объекты Vacancy"""
        vacancies_data = [
            {
                "name": "Python Dev",
                "alternate_url": "https://hh.ru/vacancy/1",
                "salary": {"from": 100000, "to": 150000, "currency": "RUR"},
                "snippet": {
                    "requirement": "Python experience",
                    "responsibility": "Backend development",
                },
                "employer": {"name": "Company A"},
            },
            {
                "name": "Java Dev",
                "alternate_url": "https://hh.ru/vacancy/2",
                "salary": None,
                "snippet": {
                    "requirement": "Java experience",
                    "responsibility": "Enterprise development",
                },
                "employer": {"name": "Company B"},
            },
        ]

        vacancies = Vacancy.cast_to_object_list(vacancies_data)

        assert len(vacancies) == 2
        assert vacancies[0].title == "Python Dev"
        assert vacancies[1].title == "Java Dev"
        assert vacancies[0].avg_salary == 125000
        assert vacancies[1].avg_salary == 0

    def test_cast_to_object_list_empty(self):
        """Тест преобразования пустого списка"""
        vacancies = Vacancy.cast_to_object_list([])
        assert vacancies == []

    def test_cast_to_object_list_invalid_data(self):
        """Тест преобразования с некорректными данными"""
        # Данные без обязательных полей name и alternate_url
        vacancies_data = [{"invalid": "data"}]
        vacancies = Vacancy.cast_to_object_list(vacancies_data)
        assert len(vacancies) == 0

        # Данные с частичными полями (нет alternate_url)
        vacancies_data2 = [{"name": "Test Job"}]
        vacancies2 = Vacancy.cast_to_object_list(vacancies_data2)
        assert len(vacancies2) == 0

        # Данные с пустыми обязательными полями
        vacancies_data3 = [{"name": "", "alternate_url": ""}]
        vacancies3 = Vacancy.cast_to_object_list(vacancies_data3)
        assert len(vacancies3) == 0

        # Корректные данные
        vacancies_data4 = [
            {
                "name": "Test Job",
                "alternate_url": "https://test.com",
                "salary": {"from": 100000, "to": 150000},
                "snippet": {"requirement": "test", "responsibility": "test"},
                "employer": {"name": "Test Company"},
            }
        ]
        vacancies4 = Vacancy.cast_to_object_list(vacancies_data4)
        assert len(vacancies4) == 1
        assert vacancies4[0].title == "Test Job"
