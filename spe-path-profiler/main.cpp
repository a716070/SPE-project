#include "profiler.h"
#include <iostream>
using namespace std;

// Adapted from the square, cube, f1 and f2 example in Sheet 3.
int square(int x) {
    enterFunction(__func__);
    int result = x * x;
    exitFunction(__func__);
    return result;
}

int cube(int x) {
    enterFunction(__func__);
    int result = x * x * x;
    exitFunction(__func__);
    return result;
}

long long f1(int repeats) {
    enterFunction(__func__);
    long long sum = 0;
    for (int i = 1; i <= repeats; i++) {
        sum += square(i);
        sum += cube(i);
    }
    exitFunction(__func__);
    return sum;
}

long long f2(int repeats) {
    enterFunction(__func__);
    long long sum = 0;
    for (int i = 1; i <= repeats; i++) {
        sum += square(i);
        sum += cube(i);
        sum += cube(i);
    }
    exitFunction(__func__);
    return sum;
}

int main() {
    int pairs, extraSquares, rounds, skip, repeats;
    if (!(cin >> pairs >> extraSquares >> rounds >> skip >> repeats) ||
        pairs < 0 || pairs > 1000 || extraSquares < 0 || extraSquares > 1000 ||
        rounds < 1 || rounds > 100 || skip < 0 || skip > rounds ||
        repeats < 1 || repeats > 100) {
        cerr << "Invalid input. Check the five limits in README.md.\n";
        return 1;
    }

    // Measure only the calculation, leaving out input and output.
    enterFunction(__func__);
    long long total = 0;
    for (int i = 1; i <= pairs; i++) {
        total += square(i);
        total += cube(i);
    }
    for (int i = 1; i <= extraSquares; i++)
        total += square(i);

    for (int j = 1; j <= rounds; j++) {
        total += f1(repeats);
        if (j > skip) total += f2(repeats);
    }
    exitFunction(__func__);

    if (!saveProfile()) {
        cerr << "Check the function markers and output files.\n";
        return 1;
    }
    cout << "Total = " << total << '\n';
    return 0;
}
