/**
 * @file ramanujan_bench.cpp
 * @brief Dodatkowy program porownawczy obliczajacy liczbe PI szeregiem Srinivasy Ramanujana.
 */
#include <iostream>
#include <vector>
#include <thread>
#include <chrono>
#include <cmath>
#include <iomanip>
#include <cstdlib>

double ramanujan_pi(int terms, int num_threads) {
    if (num_threads <= 0) num_threads = 1;
    std::vector<double> partial(num_threads, 0.0);
    std::vector<std::thread> workers;
    workers.reserve(num_threads);

    auto worker = [terms, num_threads, &partial](int tid) {
        double local_sum = 0.0;
        for (int k = tid; k < terms; k += num_threads) {
            double num = 1.0, den = 1.0;
            for (int i = 1; i <= 4 * k; ++i) num *= i;
            for (int i = 1; i <= k; ++i) den *= i;
            den = std::pow(den, 4) * std::pow(396.0, 4 * k);
            local_sum += (num * (1103.0 + 26390.0 * k)) / den;
        }
        partial[tid] = local_sum;
    };

    for (int t = 0; t < num_threads; ++t) workers.emplace_back(worker, t);
    for (auto& th : workers) if (th.joinable()) th.join();

    double sum = 0.0;
    for (double s : partial) sum += s;
    return 1.0 / (((2.0 * std::sqrt(2.0)) / 9801.0) * sum);
}

int main(int argc, char* argv[]) {
    int threads = (argc >= 2) ? std::atoi(argv[1]) : 1;
    auto t0 = std::chrono::high_resolution_clock::now();
    double pi_val = ramanujan_pi(15, threads);
    auto t1 = std::chrono::high_resolution_clock::now();
    std::chrono::duration<double, std::milli> ms = t1 - t0;
    std::cout << std::fixed << std::setprecision(15) << "PI=" << pi_val << ";TIME_MS=" << ms.count() << std::endl;
    return 0;
}