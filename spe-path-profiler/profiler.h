#ifndef PROFILER_H
#define PROFILER_H

// The same three functions can be called from C and C++.
#ifdef __cplusplus
extern "C" {
#endif

void enterFunction(const char *name);
void exitFunction(const char *name);
int saveProfile(void);

#ifdef __cplusplus
}
#endif
#endif
