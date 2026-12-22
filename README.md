# Software Performance Evaluation

This project records who called each function, how often each path ran, and how much time each function took. One C++ profiler works with the Sheet 3 example and two small C programs.

## Run all five tests

Download and extract the repository or clone it. In the folder containing this README, use Python 3.8 or later with `gcc` and `g++` on your PATH. No Python packages are needed.

| System | Command |
| --- | --- |
| Windows | `py spe-path-profiler/run.py` |
| Linux | `python3 spe-path-profiler/run.py` |

The script builds the programs, creates any missing sample inputs, runs the tests and checks the results. It writes new runs to `spe-path-profiler/build/results/`. The [recorded results](spe-path-profiler/results/) stay unchanged.

## Follow the demo

Start with [the demo input](spe-path-profiler/inputs/demo.txt) and [the C++ program](spe-path-profiler/main.cpp). The program prints `Total = 66`. The [event log](spe-path-profiler/results/demo/event_log.txt) shows 23 calls and 23 returns. The [path profile](spe-path-profiler/results/demo/path_profile.txt) groups the leaf calls into six paths.

- [Build instructions, input formats and expected results](spe-path-profiler/README.md)
- [Profiler implementation](spe-path-profiler/profiler.cpp) and [test script](spe-path-profiler/run.py)
- [C example with grades](spe-path-profiler/grades.c) and [C example with a rectangle](spe-path-profiler/rectangle.c)
