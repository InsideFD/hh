from typing import List

from .vacancy import Vacancy


def filter_vacancies(
    vacancies: List[Vacancy], filter_words: List[str]
) -> List[Vacancy]:
    """
    Фильтровать вакансии по ключевым словам

    Args:
        vacancies: Список вакансий
        filter_words: Список ключевых слов для фильтрации

    Returns:
        List[Vacancy]: Отфильтрованный список вакансий
    """
    if not filter_words:
        return vacancies

    filtered = []
    for vacancy in vacancies:
        # Создаем текст для поиска в нижнем регистре
        vacancy_text = (
            f"{vacancy.title} {vacancy.description} {vacancy.requirements}".lower()
        )

        # Проверяем, есть ли хотя бы одно ключевое слово в тексте вакансии
        # Используем точное сравнение слов
        match = False
        for word in filter_words:
            word_lower = word.lower()
            # Разбиваем текст на слова и проверяем точное совпадение
            words_in_text = vacancy_text.split()
            if word_lower in words_in_text:
                match = True
                break

        if match:
            filtered.append(vacancy)

    return filtered


def get_vacancies_by_salary(
    vacancies: List[Vacancy], salary_range: str
) -> List[Vacancy]:
    """
    Получить вакансии по диапазону зарплат

    Args:
        vacancies: Список вакансий
        salary_range: Диапазон зарплат в формате "100000-150000"

    Returns:
        List[Vacancy]: Список вакансий, удовлетворяющих диапазону зарплат
    """
    if not salary_range:
        return vacancies

    try:
        if "-" in salary_range:
            min_salary_str, max_salary_str = salary_range.split("-")
            min_salary = int(min_salary_str.strip())
            max_salary = int(max_salary_str.strip())
        else:
            min_salary = int(salary_range.strip())
            max_salary = float("inf")
    except ValueError:
        print("Неверный формат диапазона зарплат")
        return vacancies

    ranged_vacancies = []
    for vacancy in vacancies:
        if min_salary <= vacancy.avg_salary <= max_salary:
            ranged_vacancies.append(vacancy)

    return ranged_vacancies


def sort_vacancies(vacancies: List[Vacancy]) -> List[Vacancy]:
    """
    Отсортировать вакансии по убыванию зарплаты

    Args:
        vacancies: Список вакансий

    Returns:
        List[Vacancy]: Отсортированный список вакансий
    """
    return sorted(vacancies, key=lambda x: x.avg_salary, reverse=True)


def get_top_vacancies(vacancies: List[Vacancy], top_n: int) -> List[Vacancy]:
    """
    Получить топ N вакансий

    Args:
        vacancies: Список вакансий
        top_n: Количество вакансий для возврата

    Returns:
        List[Vacancy]: Список топ N вакансий (отсортированный по зарплате)
    """
    if top_n <= 0:
        return []

    # Всегда сортируем по зарплате перед возвратом топ N
    sorted_vacancies = sort_vacancies(vacancies)
    return sorted_vacancies[:top_n]


def print_vacancies(vacancies: List[Vacancy]) -> None:
    """
    Вывести вакансии в читаемом формате

    Args:
        vacancies: Список вакансий для вывода
    """
    if not vacancies:
        print("Вакансии не найдены.")
        return

    for i, vacancy in enumerate(vacancies, 1):
        print(f"\n{'=' * 50}")
        print(f"Вакансия #{i}")
        print(f"{'=' * 50}")
        print(vacancy)
        print(f"Описание: {vacancy.description[:200]}...")
        print(f"Требования: {vacancy.requirements[:200]}...")
