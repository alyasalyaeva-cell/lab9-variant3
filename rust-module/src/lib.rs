use pyo3::prelude::*;
use pyo3::types::PyBytes;

/// Функция 1: Инверсия битов
#[pyfunction]
fn invert_bytes(py: Python, data: Vec<u8>) -> PyResult<PyObject> {
    let mut result = data;
    for byte in &mut result {
        *byte = !*byte;
    }
    Ok(PyBytes::new(py, &result).into())
}

/// Функция 2: Поиск простых чисел (тяжёлые вычисления)
#[pyfunction]
fn find_primes(limit: usize) -> Vec<usize> {
    let mut primes = Vec::new();
    let mut is_prime = vec![true; limit + 1];
    
    for i in 2..=limit {
        if is_prime[i] {
            primes.push(i);
            let mut j = i * i;
            while j <= limit {
                is_prime[j] = false;
                j += i;
            }
        }
    }
    primes
}

/// Структура для экспорта в Python (как класс)
#[pyclass]
struct DataProcessor {
    processed_count: u64,
}

#[pymethods]
impl DataProcessor {
    #[new]
    fn new() -> Self {
        DataProcessor { processed_count: 0 }
    }
    
    fn process(&mut self, data: Vec<u8>) -> PyResult<Vec<u8>> {
        self.processed_count += 1;
        let mut result = data;
        for byte in &mut result {
            *byte = !*byte;
        }
        Ok(result)
    }
    
    fn get_count(&self) -> u64 {
        self.processed_count
    }
}

/// Модуль Python
#[pymodule]
fn rust_processor(_py: Python, m: &PyModule) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(invert_bytes, m)?)?;
    m.add_function(wrap_pyfunction!(find_primes, m)?)?;
    m.add_class::<DataProcessor>()?;
    Ok(())
}
