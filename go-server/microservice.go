package main

import (
    "encoding/json"
    "log"
    "net/http"
    "sync"
    "time"
)

type PrimeRequest struct {
    Limit int `json:"limit"`
}

type PrimeResponse struct {
    Primes []int `json:"primes"`
    Count  int   `json:"count"`
    Time   int64 `json:"time_ms"`
}

var primeCache = struct {
    sync.RWMutex
    data map[int][]int
}{data: make(map[int][]int)}

func findPrimes(limit int) []int {
    if limit < 2 {
        return []int{}
    }
    
    primeCache.RLock()
    if cached, ok := primeCache.data[limit]; ok {
        primeCache.RUnlock()
        return cached
    }
    primeCache.RUnlock()
    
    sieve := make([]bool, limit+1)
    for i := range sieve {
        sieve[i] = true
    }
    sieve[0], sieve[1] = false, false
    
    for i := 2; i*i <= limit; i++ {
        if sieve[i] {
            for j := i * i; j <= limit; j += i {
                sieve[j] = false
            }
        }
    }
    
    primes := make([]int, 0)
    for i := 2; i <= limit; i++ {
        if sieve[i] {
            primes = append(primes, i)
        }
    }
    
    primeCache.Lock()
    primeCache.data[limit] = primes
    primeCache.Unlock()
    
    return primes
}

func primesHandler(w http.ResponseWriter, r *http.Request) {
    if r.Method != http.MethodPost {
        http.Error(w, "Only POST allowed", http.StatusMethodNotAllowed)
        return
    }
    
    var req PrimeRequest
    if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
        http.Error(w, "Invalid JSON", http.StatusBadRequest)
        return
    }
    
    start := time.Now()
    primes := findPrimes(req.Limit)
    elapsed := time.Since(start).Milliseconds()
    
    response := PrimeResponse{
        Primes: primes,
        Count:  len(primes),
        Time:   elapsed,
    }
    
    w.Header().Set("Content-Type", "application/json")
    json.NewEncoder(w).Encode(response)
}

func healthHandler(w http.ResponseWriter, r *http.Request) {
    w.WriteHeader(http.StatusOK)
    w.Write([]byte(`{"status":"ok"}`))
}

func main() {
    http.HandleFunc("/primes", primesHandler)
    http.HandleFunc("/health", healthHandler)
    
    log.Println("Go microservice starting on :8081")
    log.Fatal(http.ListenAndServe(":8081", nil))
}