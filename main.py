from src.api import HeadHunterAPI
from src.vacancy import Vacancy
from src.file_handler import JSONSaver
from src.utils import (filter_vacancies, get_vacancies_by_salary,
                       sort_vacancies, get_top_vacancies, print_vacancies)


def user_interaction():
    """Функция для взаимодействия с пользователем"""
    print("Добро пожаловать в систему поиска вакансий!")
    print("=" * 50)

    # Инициализация компонентов
    hh_api = HeadHunterAPI()
    json_saver = JSONSaver()

    # Ввод данных от пользователя
    search_query = input("Введите поисковый запрос: ").strip()

    try:
        top_n = int(input("Введите количество вакансий для вывода в топ N: "))
    except ValueError:
        print("Неверный формат числа. Будет использовано значение по умолчанию: 10")
        top_n = 10

    filter_words = input("Введите ключевые слова для фильтрации вакансий (через пробел): ").split()
    salary_range = input("Введите диапазон зарплат (например: 100000-150000): ").strip()

    print("\nПолучаем вакансии с HeadHunter...")

    try:
        # Получение вакансий с API
        hh_vacancies_data = hh_api.get_vacancies(search_query)

        if not hh_vacancies_data:
            print("Вакансии по вашему запросу не найдены.")
            return

        # Преобразование в объекты Vacancy
        vacancies_list = Vacancy.cast_to_object_list(hh_vacancies_data)

        # Сохранение в файл
        json_saver.add_vacancies(vacancies_list)
        print(f"Получено и сохранено {len(vacancies_list)} вакансий.")

        # Фильтрация и сортировка
        filtered_vacancies = filter_vacancies(vacancies_list, filter_words)
        print(f"После фильтрации по ключевым словам: {len(filtered_vacancies)} вакансий.")

        ranged_vacancies = get_vacancies_by_salary(filtered_vacancies, salary_range)
        print(f"После фильтрации по зарплате: {len(ranged_vacancies)} вакансий.")

        sorted_vacancies = sort_vacancies(ranged_vacancies)
        top_vacancies = get_top_vacancies(sorted_vacancies, top_n)

        # Вывод результатов
        print(f"\nТоп {len(top_vacancies)} вакансий:")
        print_vacancies(top_vacancies)

        # Дополнительные возможности
        while True:
            print("\nДополнительные возможности:")
            print("1. Поиск по ключевому слову в сохраненных вакансиях")
            print("2. Выход")

            choice = input("Выберите действие (1-2): ").strip()

            if choice == '1':
                keyword = input("Введите ключевое слово для поиска: ").strip()
                found_vacancies = json_saver.get_vacancies({'keyword': keyword})
                print(f"\nНайдено {len(found_vacancies)} вакансий:")
                print_vacancies(found_vacancies)
            elif choice == '2':
                break
            else:
                print("Неверный выбор. Попробуйте снова.")

    except Exception as e:
        print(f"Произошла ошибка: {e}")


if __name__ == "__main__":
    user_interaction()
