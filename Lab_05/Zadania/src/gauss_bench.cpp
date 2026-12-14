/**
 * @file gauss_bench.cpp
 * @brief Dodatkowy program porownawczy obliczajacy liczbe PI algorytmem Gaussa-Legendre'a.
 */
#include <iostream>
#include <vector>
#include <thread>
#include <chrono>
#include <cmath>
#include <iomanip>
#include <cstdlib>

double gauss_legendre_pi(int iters, int num_threads) {
    if (num_threads <= 0) num_threads = 1;
    std::vector<std::thread> workers;
    workers.reserve(num_threads);

    double pi_res = 0.0;
    auto worker = [iters, &pi_res](int tid) {
        if (tid == 0) {
            double a = 1.0;
            double b = 1.0 / std::sqrt(2.0);
            double t = 0.25;
            double p = 1.0;
            for (int i = 0; i < iters; ++i) {
                double a_next = (a + b) * 0.5;
                double b_next = std::sqrt(a * b);
                double diff = a - a_next;
                t -= p * diff * diff;
                a = a_next;
                b = b_next;
                p *= 2.0;
            }
            pi_res = ((a + b) * (a + b)) / (4.0 * t);
        }
    };

    for (int t = 0; t < num_threads; ++t) workers.emplace_back(worker, t);
    for (auto& th : workers) if (th.joinable()) th.join();
    return pi_res;
}

int main(int argc, char* argv[]) {
    int threads = (argc >= 2) ? std::atoi(argv[1]) : 1;
    auto t0 = std::chrono::high_resolution_clock::now();
    double pi_val = gauss_legendre_pi(10, threads);
    auto t1 = std::chrono::high_resolution_clock::now();
    std::chrono::duration<double, std::milli> ms = t1 - t0;
    std::cout << std::fixed << std::setprecision(15) << "PI=" << pi_val << ";TIME_MS=" << ms.count() << std::endl;
    return 0;
}