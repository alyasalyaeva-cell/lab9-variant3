import subprocess
import socket
import json
import os
import rust_math
import time

# ========== ТЕСТ ЗАДАНИЯ 3: Go subprocess ==========
def test_go_subprocess():
    print("\n1. ТЕСТ ЗАДАНИЯ 3: Go подпроцесс")
    go_exe = os.path.abspath("../go-server/calculator.exe")
    
    # Тестовые данные
    test_data = {"values": [10, 20, 30, 40, 50]}
    
    proc = subprocess.Popen(
        [go_exe],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    out, err = proc.communicate(json.dumps(test_data).encode())
    
    if err:
        print(f"Ошибка: {err.decode()}")
    
    result = json.loads(out)
    expected_sum = sum(test_data["values"])
    
    assert result["sum"] == expected_sum
    print(f"✅ Go подпроцесс: {test_data['values']} -> сумма {result['sum']}")

# ========== ТЕСТ ЗАДАНИЯ 5: TCP клиент ==========
def test_tcp_client():
    print("\n2. ТЕСТ ЗАДАНИЯ 5: TCP клиент")
    
    # Проверяем, запущен ли TCP сервер
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 9000))
        
        # Отправляем числа
        message = "10 20 30 40 50"
        sock.send(message.encode())
        
        # Получаем ответ
        response = sock.recv(1024).decode()
        sock.close()
        
        print(f"   Отправлено: {message}")
        print(f"   Получено: {response.strip()}")
        print("✅ TCP тест выполнен (сервер должен быть запущен)")
    except ConnectionRefusedError:
        print("❌ TCP сервер не запущен. Запустите: cd go-server && calculator.exe tcp")

# ========== ТЕСТ ЗАДАНИЯ 8: Rust модуль ==========
def test_rust_module():
    print("\n3. ТЕСТ ЗАДАНИЯ 8: Rust модуль")
    
    # Тест Фибоначчи
    fib_tests = [(0, 0), (1, 1), (10, 55), (20, 6765)]
    for n, expected in fib_tests:
        result = rust_math.fibonacci(n)
        assert result == expected
        print(f"   fibonacci({n}) = {result} ✅")
    
    # Тест простых чисел
    prime_tests = [(2, True), (17, True), (4, False), (25, False)]
    for n, expected in prime_tests:
        result = rust_math.is_prime(n)
        assert result == expected
        print(f"   is_prime({n}) = {result} ✅")
    
    # Тест НОД
    gcd_tests = [((48, 18), 6), ((100, 35), 5), ((17, 19), 1)]
    for (a, b), expected in gcd_tests:
        result = rust_math.gcd(a, b)
        assert result == expected
        print(f"   gcd({a}, {b}) = {result} ✅")

# ========== ЗАПУСК ВСЕХ ТЕСТОВ ==========
if __name__ == "__main__":
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ ВАРИАНТА 3")
    print("=" * 60)
    
    test_go_subprocess()
    test_tcp_client()
    test_rust_module()
    
    print("\n" + "=" * 60)
    print("✅ Все тесты выполнены!")