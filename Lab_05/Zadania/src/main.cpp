/**
 * @file main.cpp
 * @brief Wielowatkowe obliczanie liczby PI metoda calkowania numerycznego (Projekt P5).
 * @author Krzysztof Zdzieszynski
 * @date 2026
 */
#include <iostream>
#include <vector>
#include <thread>
#include <chrono>
#include <iomanip>
#include <cstdlib>

/**
 * @brief Oblicza przyblizona wartosc PI metoda punktu srodkowego na wielu watkach.
 * @param num_steps Liczba podzialow przedzialu calkowania.
 * @param num_threads Liczba watkow roboczych (1-50).
 * @return Przyblizona wartosc liczby PI.
 */
double calculate_pi_parallel(long long num_steps, int num_threads) {
    if (num_threads <= 0) num_threads = 1;
    if (num_steps <= 0) return 0.0;
    const double step = 1.0 / static_cast<double>(num_steps);
    std::vector<double> partial_sums(num_threads, 0.0);
    std::vector<std::thread> workers;
    workers.reserve(num_threads);
    auto worker_lambda = [num_steps, num_threads, step, &partial_sums](int thread_id) {
        long long chunk = num_steps / num_threads;
        long long start = thread_id * chunk;
        long long end = (thread_id == num_threads - 1) ? num_steps : start + chunk;
        double local_sum = 0.0;
        for (long long i = start; i < end; ++i) {
            double x = (static_cast<double>(i) + 0.5) * step;
            local_sum += 4.0 / (1.0 + x * x);
        }
        partial_sums[thread_id] = local_sum;
    };
    for (int t = 0; t < num_threads; ++t) workers.emplace_back(worker_lambda, t);
    for (auto& th : workers) if (th.joinable()) th.join();
    double total = 0.0;
    for (double s : partial_sums) total += s;
    return total * step;
}

/**
 * @brief Funkcja glowna programu.
 */
int main(int argc, char* argv[]) {
    long long num_steps = 0;
    int num_threads = 1;
    if (argc >= 3) {
        num_steps = std::atoll(argv[1]);
        num_threads = std::atoi(argv[2]);
    } else {
        std::cout << "Podaj liczbe podzialow: "; std::cin >> num_steps;
        std::cout << "Podaj liczbe watkow (1-50): "; std::cin >> num_threads;
    }
    auto t0 = std::chrono::high_resolution_clock::now();
    double pi_est = calculate_pi_parallel(num_steps, num_threads);
    auto t1 = std::chrono::high_resolution_clock::now();
    std::chrono::duration<double, std::milli> ms = t1 - t0;
    std::cout << std::fixed << std::setprecision(15)
              << "STEPS=" << num_steps << ";THREADS=" << num_threads
              << ";PI=" << pi_est << ";TIME_MS=" << ms.count() << std::endl;
    return 0;
}