#include "profiler.h"
#include <stdio.h>

int isPass(int mark) {
    enterFunction(__func__);
    int passed = mark >= 50;
    exitFunction(__func__);
    return passed;
}

int countPassed(const int marks[], int n) {
    enterFunction(__func__);
    int count = 0;
    for (int i = 0; i < n; i++)
        count += isPass(marks[i]);
    exitFunction(__func__);
    return count;
}

double average(const int marks[], int n) {
    enterFunction(__func__);
    int sum = 0;
    for (int i = 0; i < n; i++)
        sum += marks[i];
    double mean = (double)sum / n;
    exitFunction(__func__);
    return mean;
}

int main(void) {
    int n, marks[100];
    if (scanf("%d", &n) != 1 || n < 1 || n > 100) return 1;
    for (int i = 0; i < n; i++) {
        if (scanf("%d", &marks[i]) != 1 || marks[i] < 0 || marks[i] > 100)
            return 1;
    }

    enterFunction(__func__);
    int passed = countPassed(marks, n);
    double mean = average(marks, n);
    exitFunction(__func__);

    if (!saveProfile()) return 1;
    printf("Passed = %d of %d\nAverage = %.2f\n", passed, n, mean);
    return 0;
}
