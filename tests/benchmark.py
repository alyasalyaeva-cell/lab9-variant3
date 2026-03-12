import timeit
import rust_processor
import random

def python_invert_bytes(data):
    """Чистая Python реализация инверсии битов"""
    return bytes([~b & 0xFF for b in data])

def python_find_primes(limit):
    """Чистая Python реализация поиска простых чисел"""
    primes = []
    is_prime = [True] * (limit + 1)
    for i in range(2, limit + 1):
        if is_prime[i]:
            primes.append(i)
            for j in range(i * i, limit + 1, i):
                is_prime[j] = False
    return primes

if __name__ == "__main__":
    print("=" * 50)
    print("СРАВНЕНИЕ ПРОИЗВОДИТЕЛЬНОСТИ PYTHON VS RUST")
    print("=" * 50)
    
    # Тест 1: Инверсия байтов
    print("\n1. Инверсия байтов (100000 байт, 1000 итераций):")
    data = bytes([random.randint(0, 255) for _ in range(100000)])
    
    python_time = timeit.timeit(lambda: python_invert_bytes(data), number=1000)
    rust_time = timeit.timeit(lambda: rust_processor.invert_bytes(data), number=1000)
    
    print(f"   Python: {python_time:.4f} секунд")
    print(f"   Rust:   {rust_time:.4f} секунд")
    print(f"   Rust быстрее в {python_time/rust_time:.2f} раз")
    
    # Тест 2: Поиск простых чисел
    print("\n2. Поиск простых чисел до 100000 (10 итераций):")
    
    python_time = timeit.timeit(lambda: python_find_primes(100000), number=10)
    rust_time = timeit.timeit(lambda: rust_processor.find_primes(100000), number=10)
    
    print(f"   Python: {python_time:.4f} секунд")
    print(f"   Rust:   {rust_time:.4f} секунд")
    print(f"   Rust быстрее в {python_time/rust_time:.2f} раз")