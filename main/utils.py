import random
from .models import Quote


def get_random_quote():
    """Получить случайную цитату с учетом веса"""
    quotes = list(Quote.objects.all())

    if not quotes:
        return None

    # Создаем список весов
    weights = [quote.weight for quote in quotes]

    # Выбираем цитату с учетом весов
    chosen_quote = random.choices(quotes, weights=weights, k=1)[0]

    # Увеличиваем счетчик просмотров
    chosen_quote.increment_views()

    return chosen_quote