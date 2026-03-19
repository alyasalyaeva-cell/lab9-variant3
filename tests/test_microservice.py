import requests
import json
import time

def test_microservice():
    print("\n4. ТЕСТ ЗАДАНИЯ П1: Go микросервис")
    
    try:
        # Проверка health endpoint
        response = requests.get("http://localhost:8081/health", timeout=2)
        if response.status_code == 200:
            print("   ✅ Микросервис доступен")
        
        # Тест вычисления простых чисел
        data = {"limit": 100}
        response = requests.post("http://localhost:8081/primes", json=data, timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            print(f"   Простые числа до 100: {result['count']} штук")
            print(f"   Время вычисления: {result['time_ms']} мс")
            assert result['count'] == 25
            print("   ✅ Микросервис работает корректно")
        else:
            print(f"   ❌ Ошибка: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("   ❌ Микросервис не запущен. Запустите: cd go-server && microservice.exe")

if __name__ == "__main__":
    test_microservice()