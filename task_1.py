from pathlib import Path
from timeit import repeat
from statistics import mean

def build_shift_table(pattern: str) -> dict[str, int]:
    # Створення таблиці зсувів для табл Б-М
    length = len(pattern)
    # Для кожного символу зписуємо на скільки позицій можемо зсунути шаблон
    return {pattern[i]: length - i -1 for i in range(length -1)}

def boyer_moore_search(text: str, pattern: str) -> int:
    # Пошук підрядка алгоритмом Б-М
    if pattern == "":
        return 0
    
    n = len(text)
    m = len(pattern)

    if m > n:
        return -1
    
    shift_table = build_shift_table(pattern)
    i = 0
    # Порівнюємо шаблон справа на ліво
    while i <= n - m:
        j = m -1

        while j >= 0 and text[i + j] == pattern[j]:
            j -= 1

        if j < 0:
            return i
        # Якщо сиволи не збіглися, зсуваємо шаблон за табл. зсувів
        i += shift_table.get(text[i + m -1], m)

    return -1

def compute_lps(pattern: str) -> list[int]:
    # Обчислює LPS масив для алгоритму KMP
    lps = [0] * len(pattern)
    length = 0
    i = 1
    # LPS показує довжину найбільшого префікса, який є і суфіксом
    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        elif length != 0:
            length = lps[length -1]
        else:
            lps[i] = 0
            i += 1

    return lps

def kmp_search(text: str, pattern:str) -> int:
    # Пошук підрядка алг KMP
    if pattern == "":
        return 0
    
    n = len(text)
    m = len(pattern)

    if m > n:
        return -1
    
    lps = compute_lps(pattern)
    i = 0
    j = 0
    # KMP не повертаєтья по тексту, а використовує LPS масив
    while i < n:
        if text[i] == pattern[j]:
            i += 1
            j += 1

            if j == m:
                return i - j
        elif j != 0:
            j = lps[j-1]
        else:
            i += 1

    return -1

def rabin_karp_search(text: str, pattern:str) -> int:
    # Пошук підрядка алгоритмом Р-К
    if pattern == "":
        return 0
    
    n = len(text)
    m = len(pattern)

    if m > n:
        return -1
    
    base = 256
    modulus = 101
    pattern_hash = 0
    text_hash = 0
    high_order = 1

    # Значення для видалення першого символу з поточного хешу
    for _ in range(m-1):
        high_order = (high_order * base) % modulus

    # Обчислюємо початкові хеші для шаблону і першого фрагменту
    for i in range(m):
        pattern_hash = (base * pattern_hash + ord(pattern[i])) % modulus
        text_hash = (base * text_hash + ord(text[i])) % modulus

    for i in range(n - m + 1):
        # Якщо хеші однакові, + перевіряємо сам текст
        if pattern_hash == text_hash and text[i:i + m] == pattern:
            return i
        
        # Оновлюємо хеш для наступного фрагменту
        if i < n - m:
            text_hash = (
                base * (text_hash - ord(text[i]) * high_order) + ord(text[i + m])
            ) % modulus

    return -1
# Завнвтаження першого знайденого файлу
def load_text(possible_filenames: list[str]) -> str:
    for filename in possible_filenames:
        path = Path(filename)
        if path.exists():
            return path.read_text(encoding="utf-8")
        
    raise FileNotFoundError(f"No file: {possible_filenames}")

def measure_time(function, text:str, pattern: str, number: int = 500, repeats: int = 5) -> float:
    # Вимірює середній час, запускає кілька разів для точності 
    result = repeat(lambda: function(text, pattern), number=number, repeat=repeats)
    return mean(result) / number * 1000

def print_table(rows: list[dict]) -> None:
    print(f"{'Текст':<10} | {'Тип':<9} | {'Алгоритм':<22} | {'Індекс':>6} | {'Час. мс':>10}")
    print("-" * 76)

    for row in rows:
        print(
            f"{row['article']:<10} | "
            f"{row['pattern_type']:<9} | "
            f"{row['algorithm']:<22} | "
            f"{row['index']:>6} | "
            f"{row['time_ms']:>10.6f} | "
        )

def main() -> None:
    articles = {
        "Стаття 1":["article1.txt"],
        "Стаття 2":["article2.txt"],
    }
    # реальний та вигаданий підрядок
    patterns = {
        "Стаття 1": {
            "наявний": "виявлення найбільш популярних алгоритмів",
            "вигаданий": "вигаданий_підрядок_ххх_12345",
        },
        "Стаття 2": {
            "наявний": "важливою складовою соціальних мереж",
            "вигаданий": "вигаданий_підрядок_ххх_12345",
        },
    }

    # Словник алгоритмів
    algorithms = {
        "Боєра-Мура": boyer_moore_search,
        "Кнута-Морріса-Пратта": kmp_search,
        "Рабіна-Карпа": rabin_karp_search,
    }

    rows =[]

    # Запус алгоритмів для кожної статті і кожного підрядка
    for article_name, filenames in articles.items():
        text = load_text(filenames)

        for pattern_type, pattern in patterns[article_name].items():
            for algorithm_name, algorithm_function in algorithms.items():
                index = algorithm_function(text, pattern)
                time_ms = measure_time(algorithm_function, text, pattern)

                rows.append({
                    "article": article_name,
                    "pattern_type": pattern_type,
                    "pattern": pattern,
                    "algorithm": algorithm_name,
                    "index": index,
                    "time_ms": time_ms,
                })

    print("Рез-ти вимірювання timeit")
    print("Час - середній час одого запуску, мс. / -1 - підрядок не знайдено.\n")
    print_table(rows)

    print("\nНайшвидший алгоритм для кожної статті за серденім часом двох типів підрядків:")
    # Визначаємо найшвидший алгоритм окремо
    for article_name in articles:
        averages = {}

        for algorithm_name in algorithms:
            values = [
                row["time_ms"]
                for row in rows
                if row["article"] == article_name and row["algorithm"] == algorithm_name
            ]

            averages[algorithm_name] = mean(values)

        fastest_algorithm = min(averages, key=averages.get)
        print(f"- {article_name}: {fastest_algorithm} — {averages[fastest_algorithm]:.6f} мс")

    # Визначаємо найшвидший алгоритм загалом
    overall = {}
    for algorithm_name in algorithms:
        values = [row["time_ms"] for row in rows if row["algorithm"] == algorithm_name]
        overall[algorithm_name] = mean(values)

    fastest_overall = min(overall, key=overall.get)
    print("\nСередній час загалом:")
    for algorithm_name, avg_time in overall.items():
        print(f"- {algorithm_name}: {avg_time:.6f} мс")

    print(f"\nНайшвидший алгоритм загалом: {fastest_overall}.")


if __name__ == "__main__":
    main()