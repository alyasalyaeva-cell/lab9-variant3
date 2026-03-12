package main

import (
    "encoding/binary"
    "fmt"
    "io"
    "log"
    "net"
    "net/http"
    "sync"
    "time"
)

// Структура для задачи фоновой обработки
type Task struct {
    ID        int
    Data      []byte
    CreatedAt time.Time
}

// Канал для фоновых задач
var taskQueue = make(chan Task, 100)
var taskCounter int
var mu sync.Mutex
var results = make(map[int][]byte)

// Горутина для фоновой обработки (Задание 2)
func backgroundWorker() {
    for task := range taskQueue {
        log.Printf("Worker: processing task %d", task.ID)
        
        // Имитация тяжёлой обработки
        time.Sleep(2 * time.Second)
        
        // Обработка данных - инверсия битов
        processed := make([]byte, len(task.Data))
        for i, b := range task.Data {
            processed[i] = ^b // побитовая инверсия
        }
        
        // Сохраняем результат
        mu.Lock()
        results[task.ID] = processed
        mu.Unlock()
        
        log.Printf("Worker: completed task %d", task.ID)
    }
}

// Обработчик HTTP-запросов (Задание 1)
func handleProcess(w http.ResponseWriter, r *http.Request) {
    if r.Method != http.MethodPost {
        http.Error(w, "Only POST allowed", http.StatusMethodNotAllowed)
        return
    }

    // Читаем бинарные данные из тела запроса
    data, err := io.ReadAll(r.Body)
    if err != nil {
        http.Error(w, "Failed to read body", http.StatusBadRequest)
        return
    }
    defer r.Body.Close()

    // Создаём задачу
    mu.Lock()
    taskCounter++
    taskID := taskCounter
    mu.Unlock()

    task := Task{
        ID:        taskID,
        Data:      data,
        CreatedAt: time.Now(),
    }

    // Отправляем в очередь для фоновой обработки
    taskQueue <- task

    // Отвечаем клиенту с ID задачи (бинарный формат)
    response := make([]byte, 8)
    binary.LittleEndian.PutUint64(response, uint64(taskID))
    w.Header().Set("Content-Type", "application/octet-stream")
    w.WriteHeader(http.StatusAccepted)
    w.Write(response)
}

// Обработчик для получения результата
func handleResult(w http.ResponseWriter, r *http.Request) {
    if r.Method != http.MethodGet {
        http.Error(w, "Only GET allowed", http.StatusMethodNotAllowed)
        return
    }

    // Получаем ID задачи из query-параметра
    taskIDStr := r.URL.Query().Get("id")
    if taskIDStr == "" {
        http.Error(w, "Missing task ID", http.StatusBadRequest)
        return
    }

    var taskID int
    fmt.Sscanf(taskIDStr, "%d", &taskID)

    mu.Lock()
    result, exists := results[taskID]
    mu.Unlock()

    if !exists {
        http.Error(w, "Task not found or not completed", http.StatusNotFound)
        return
    }

    // Отдаём результат
    w.Header().Set("Content-Type", "application/octet-stream")
    w.Write(result)
}

func main() {
    // Запускаем фоновый воркер (горутина)
    go backgroundWorker()

    // Настраиваем HTTP-маршруты
    http.HandleFunc("/process", handleProcess)
    http.HandleFunc("/result", handleResult)

    log.Println("HTTP server starting on :8080")
    log.Fatal(http.ListenAndServe(":8080", nil))
}