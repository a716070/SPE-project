#include "profiler.h"
#include <stdio.h>

int magnitude(int x) {
    enterFunction(__func__);
    int result = (x < 0) ? -x : x;
    exitFunction(__func__);
    return result;
}

int length(int a, int b) {
    enterFunction(__func__);
    int result = magnitude(a - b);
    exitFunction(__func__);
    return result;
}

int area(int x1, int y1, int x2, int y2) {
    enterFunction(__func__);
    int width = length(x1, x2);
    int height = length(y1, y2);
    int result = width * height;
    exitFunction(__func__);
    return result;
}

int perimeter(int x1, int y1, int x2, int y2) {
    enterFunction(__func__);
    int width = length(x1, x2);
    int height = length(y1, y2);
    int result = 2 * (width + height);
    exitFunction(__func__);
    return result;
}

int main(void) {
    int x1, y1, x2, y2;
    if (scanf("%d %d %d %d", &x1, &y1, &x2, &y2) != 4) return 1;
    if (x1 < -1000 || x1 > 1000 || y1 < -1000 || y1 > 1000 ||
        x2 < -1000 || x2 > 1000 || y2 < -1000 || y2 > 1000) return 1;

    enterFunction(__func__);
    int a = area(x1, y1, x2, y2);
    int p = perimeter(x1, y1, x2, y2);
    exitFunction(__func__);

    if (!saveProfile()) return 1;
    printf("Area = %d\nPerimeter = %d\n", a, p);
    return 0;
}
