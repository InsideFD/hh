from typing import Any, Dict, List, Optional


class Vacancy:
    """Класс для работы с вакансиями"""

    __slots__ = [
        "_title",
        "_url",
        "_salary",
        "_description",
        "_requirements",
        "_company",
    ]

    def __init__(
        self,
        title: str,
        url: str,
        salary: Optional[Dict[str, Any]],
        description: str,
        requirements: str,
        company: str,
    ):
        self._title = self._validate_title(title)
        self._url = self._validate_url(url)
        self._salary = self._validate_salary(salary)
        self._description = self._validate_description(description)
        self._requirements = self._validate_requirements(requirements)
        self._company = self._validate_company(company)

    # Валидационные методы
    def _validate_title(self, title: str) -> str:
        """Валидация названия вакансии"""
        if not title or not isinstance(title, str):
            return "Название не указано"
        return title

    def _validate_url(self, url: str) -> str:
        """Валидация URL вакансии"""
        if not url or not isinstance(url, str) or not url.startswith("http"):
            return "URL не указан"
        return url

    def _validate_salary(self, salary: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Валидация зарплаты"""
        if not salary:
            return {"from": 0, "to": 0, "currency": "Не указана", "gross": False}

        validated_salary = {}
        validated_salary["from"] = salary.get("from", 0) or 0
        validated_salary["to"] = salary.get("to", 0) or 0
        validated_salary["currency"] = salary.get("currency", "Не указана")
        validated_salary["gross"] = salary.get("gross", False)

        return validated_salary

    def _validate_description(self, description: str) -> str:
        """Валидация описания"""
        if not description or not isinstance(description, str):
            return "Описание не указано"
        return description

    def _validate_requirements(self, requirements: str) -> str:
        """Валидация требований"""
        if not requirements or not isinstance(requirements, str):
            return "Требования не указаны"
        return requirements

    def _validate_company(self, company: str) -> str:
        """Валидация названия компании"""
        if not company or not isinstance(company, str):
            return "Компания не указана"
        return company

    # Геттеры
    @property
    def title(self) -> str:
        return self._title

    @property
    def url(self) -> str:
        return self._url

    @property
    def salary(self) -> Dict[str, Any]:
        return self._salary

    @property
    def description(self) -> str:
        return self._description

    @property
    def requirements(self) -> str:
        return self._requirements

    @property
    def company(self) -> str:
        return self._company

    @property
    def avg_salary(self) -> int:
        """Вычисление средней зарплаты"""
        from_salary = self._salary.get("from", 0) or 0
        to_salary = self._salary.get("to", 0) or 0

        if from_salary and to_salary:
            return (from_salary + to_salary) // 2
        elif from_salary:
            return from_salary
        elif to_salary:
            return to_salary
        else:
            return 0

    def __eq__(self, other) -> bool:
        if not isinstance(other, Vacancy):
            return False
        return self.avg_salary == other.avg_salary

    def __lt__(self, other) -> bool:
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary < other.avg_salary

    def __le__(self, other) -> bool:
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary <= other.avg_salary

    def __gt__(self, other) -> bool:
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary > other.avg_salary

    def __ge__(self, other) -> bool:
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary >= other.avg_salary

    def __str__(self) -> str:
        salary_info = f"{self.avg_salary} {self._salary.get('currency', '')}"
        if self.avg_salary == 0:
            salary_info = "Зарплата не указана"

        return (
            f"Вакансия: {self._title}\n"
            f"Компания: {self._company}\n"
            f"Зарплата: {salary_info}\n"
            f"Ссылка: {self._url}\n"
        )

    def to_dict(self) -> Dict[str, Any]:
        """Преобразование вакансии в словарь"""
        return {
            "title": self._title,
            "url": self._url,
            "salary": self._salary,
            "description": self._description,
            "requirements": self._requirements,
            "company": self._company,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Vacancy":
        """Создание вакансии из словаря"""
        return cls(
            title=data.get("title", ""),
            url=data.get("url", ""),
            salary=data.get("salary"),
            description=data.get("description", ""),
            requirements=data.get("requirements", ""),
            company=data.get("company", ""),
        )

    @classmethod
    def cast_to_object_list(
        cls, vacancies_data: List[Dict[str, Any]]
    ) -> List["Vacancy"]:
        """Преобразование списка словарей в список объектов Vacancy"""
        vacancies = []
        for vacancy_data in vacancies_data:
            try:
                # Проверяем, что это словарь и есть минимальные необходимые данные
                if not isinstance(vacancy_data, dict):
                    continue

                # Проверяем обязательные поля
                name = vacancy_data.get("name")
                alternate_url = vacancy_data.get("alternate_url")

                # Если нет обязательных полей, пропускаем эту вакансию
                if not name or not alternate_url:
                    continue

                # Извлекаем данные из структуры hh.ru
                salary = vacancy_data.get("salary")
                snippet = vacancy_data.get("snippet", {})
                employer = vacancy_data.get("employer", {})

                vacancy = cls(
                    title=str(name) if name else "",
                    url=str(alternate_url) if alternate_url else "",
                    salary=salary,
                    description=str(snippet.get("responsibility", "")),
                    requirements=str(snippet.get("requirement", "")),
                    company=str(employer.get("name", "")),
                )
                vacancies.append(vacancy)
            except Exception as e:
                print(f"Ошибка при создании вакансии из данных {vacancy_data}: {e}")
                continue

        return vacancies
