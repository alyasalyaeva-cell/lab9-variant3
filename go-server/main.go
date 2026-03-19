package main

import (
    "encoding/json"
    "fmt"
    "io"
    "log"
    "net"
    "os"
)

// Структура для JSON (Задание 3)
type Numbers struct {
    Values []int `json:"values"`
}

type Result struct {
    Sum int `json:"sum"`
}

// Обработка JSON из stdin (Задание 3)
func processJSON() {
    var nums Numbers
    err := json.NewDecoder(os.Stdin).Decode(&nums)
    if err != nil {
        log.Fatal("JSON decode error:", err)
    }

    sum := 0
    for _, v := range nums.Values {
        sum += v
    }

    json.NewEncoder(os.Stdout).Encode(Result{Sum: sum})
}

// Обработка TCP подключений (Задание 5)
func handleTCPConnection(conn net.Conn) {
    defer conn.Close()
    
    // Читаем данные от клиента
    buffer := make([]byte, 1024)
    n, err := conn.Read(buffer)
    if err != nil {
        if err != io.EOF {
            log.Printf("Error reading: %v", err)
        }
        return
    }

    // Парсим числа
    var nums []int
    data := buffer[:n]
    for i := 0; i < len(data); i++ {
        if data[i] >= '0' && data[i] <= '9' {
            num := 0
            for i < len(data) && data[i] >= '0' && data[i] <= '9' {
                num = num*10 + int(data[i]-'0')
                i++
            }
            nums = append(nums, num)
        }
    }

    // Вычисляем сумму
    sum := 0
    for _, v := range nums {
        sum += v
    }

    // Отправляем результат
    response := fmt.Sprintf("Sum: %d\n", sum)
    conn.Write([]byte(response))
}

// TCP сервер
func startTCPServer() {
    listener, err := net.Listen("tcp", ":9000")
    if err != nil {
        log.Fatal("TCP server error:", err)
    }
    defer listener.Close()

    log.Println("TCP server listening on :9000")

    for {
        conn, err := listener.Accept()
        if err != nil {
            log.Printf("Accept error: %v", err)
            continue
        }
        go handleTCPConnection(conn)
    }
}

func main() {
    // Проверка режима работы
    if len(os.Args) > 1 && os.Args[1] == "tcp" {
        // Запуск TCP сервера
        startTCPServer()
    } else {
        // Режим подпроцесса (Задание 3)
        processJSON()
    }
}