import subprocess
import requests
import rust_processor
import time
import struct
import json
import pytest

class TestGoServer:
    """Тесты для Go HTTP сервера"""
    
    def test_go_process_binary(self):
        """Тест отправки бинарных данных в Go сервер"""
        # Тестовые данные
        test_data = bytes([10, 20, 30, 40, 50])
        
        try:
            # Отправляем на обработку
            response = requests.post(
                "http://localhost:8080/process",
                data=test_data,
                headers={"Content-Type": "application/octet-stream"},
                timeout=5
            )
            
            assert response.status_code == 202
            # Получаем ID задачи (8 байт, little-endian)
            task_id = struct.unpack("<Q", response.content)[0]
            assert task_id > 0
            
            # Ждём обработки
            time.sleep(3)
            
            # Получаем результат
            result = requests.get(f"http://localhost:8080/result?id={task_id}", timeout=5)
            assert result.status_code == 200
            
            # Проверяем что данные изменились (инверсия битов)
            assert result.content != test_data
            print(f"Go test passed: {test_data} -> {result.content}")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Go server is not running. Start it with: cd go-server && go run main.go")

class TestRustModule:
    """Тесты для Rust модуля"""
    
    def test_invert_bytes(self):
        """Тест функции инверсии битов"""
        test_data = bytes([1, 2, 3, 4, 5])
        result = rust_processor.invert_bytes(test_data)
        
        assert isinstance(result, bytes)
        assert len(result) == len(test_data)
        assert result != test_data
        
        # Проверяем правильность инверсии
        expected = bytes([~b & 0xFF for b in test_data])
        assert result == expected
        print(f"Rust invert_bytes test passed")
    
    def test_find_primes(self):
        """Тест поиска простых чисел"""
        primes = rust_processor.find_primes(20)
        expected = [2, 3, 5, 7, 11, 13, 17, 19]
        assert primes == expected
        print(f"Rust find_primes test passed")
    
    def test_data_processor_class(self):
        """Тест класса DataProcessor из Rust"""
        processor = rust_processor.DataProcessor()
        assert processor.get_count() == 0
        
        test_data = bytes([10, 20, 30])
        result1 = processor.process(test_data)
        result2 = processor.process(test_data)
        
        assert processor.get_count() == 2
        assert result1 != test_data
        assert result1 == result2  # Должны быть одинаковыми
        print(f"Rust class test passed")

class TestGoSubprocess:
    """Тест вызова Go бинаря как подпроцесса"""
    
    def test_go_subprocess_json(self):
        """Запуск Go программы как подпроцесса с JSON"""
        # Запускаем Go программу
        proc = subprocess.Popen(
            ["go-server.exe"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd="../go-server"
        )
        
        # Отправляем JSON
        input_data = json.dumps({"numbers": [1, 2, 3, 4, 5]}).encode()
        output, error = proc.communicate(input_data)
        
        if error:
            print(f"Go error: {error.decode()}")
        
        # Проверяем результат
        result = json.loads(output)
        assert result["sum"] == 55  # 1+4+9+16+25 = 55
        print(f"Go subprocess test passed: {result}")

if __name__ == "__main__":
    # Ручной запуск тестов
    print("=== Testing Go Subprocess ===")
    test_sub = TestGoSubprocess()
    test_sub.test_go_subprocess_json()
    
    print("\n=== Testing Rust Module ===")
    test_rust = TestRustModule()
    test_rust.test_invert_bytes()
    test_rust.test_find_primes()
    test_rust.test_data_processor_class()