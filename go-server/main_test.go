package main

import (
    "bytes"
    "net/http"
    "net/http/httptest"
    "testing"
)

func TestProcessEndpoint(t *testing.T) {
    // Создаём тестовый запрос
    req := httptest.NewRequest("POST", "/process", bytes.NewReader([]byte{1, 2, 3, 4}))
    w := httptest.NewRecorder()
    
    handleProcess(w, req)
    
    resp := w.Result()
    if resp.StatusCode != http.StatusAccepted {
        t.Errorf("Expected status Accepted, got %v", resp.StatusCode)
    }
    
    // Проверяем что вернулось 8 байт (ID задачи)
    if len(w.Body.Bytes()) != 8 {
        t.Errorf("Expected 8 bytes, got %d", len(w.Body.Bytes()))
    }
}