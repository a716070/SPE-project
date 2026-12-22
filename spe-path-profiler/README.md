# Function path profiler

This project measures calls in three small programs. The C++ example uses the functions from Sheet 3. The two C examples process student marks and calculate the area and perimeter of a rectangle. All three use the same profiler.

## Run the examples

Open a terminal in the folder containing this README. You need Python 3.8 or later, GCC and G++ with C11 and C++17 support. On Windows you can use MinGW-w64 with both compilers on PATH. The script uses the Python standard library.

On Windows, run `py run.py`. On Linux, run `python3 run.py`. The script compiles the programs in `build/`, creates any missing sample inputs, runs five tests and saves each new run under `build/results/`. The `results/` folder contains the original runs used in the report. You can compare the two folders without losing those measurements.

Expected output

```text
PASS demo: 6 paths, 46 events
PASS sheet3: 6 paths, 2950 events
PASS sheet3_log: 6 paths, 2516 events
PASS grades: 2 paths, 16 events
PASS rectangle: 2 paths, 22 events
```

The checks cover the calculations, path counts, matching START and END events, caller names and function counts. For each saved log, the script compares the new events, callers and functions in order. It also checks timing independently. It adds each gap between events to the inclusive time of every function on the stack and to the exclusive time of the top function. The saved runs used GCC/G++ 14.2 on Linux with optimization disabled (`-O0`). Call counts should match on other machines. Times will change.

## Try one input by hand

For the C++ example, Python is optional. In Windows Command Prompt use

```bat
g++ -std=c++17 -O0 main.cpp profiler.cpp -o numbers.exe
numbers.exe < inputs\demo.txt
```

In PowerShell use the same compile command, then `Get-Content inputs/demo.txt | .\numbers.exe`.

On Linux use

```sh
g++ -std=c++17 -O0 main.cpp profiler.cpp -o numbers
./numbers < inputs/demo.txt
```

The demo prints `Total = 66`. A manual run writes three profiling files in the current directory. The script puts each run in a separate folder and also saves the terminal output as `output.txt`.

For a custom run, start the executable without redirection and type five integers separated by spaces. For example, type `2 1 2 1 2` and press Enter. Keep the supplied inputs unchanged for the five tests. To recreate an input, move that file out of `inputs/` and run the script again. The sample values are listed at the end of `run.py`.

| Input in order | Meaning | Range |
| --- | --- | --- |
| pairs | Direct square and cube pairs in main | 0 to 1000 |
| extraSquares | More direct square calls | 0 to 1000 |
| rounds | Number of calls to f1 | 1 to 100 |
| skip | Initial rounds that skip f2 | 0 to rounds |
| repeats | Loop iterations per f1 or f2 call | 1 to 100 |

In each iteration, f1 calls square and cube once each. The f2 function calls square once and cube twice. The program adds the returned numbers and prints the total.

- `inputs/demo.txt` gives a short trace for checking by hand.
- `inputs/sheet3.txt` uses `99 49 49 6 5` to reproduce the six non-empty paths from the workbook's path analysis tab.
- `inputs/sheet3_log.txt` uses `10 10 49 6 5` to reproduce the Event_Log tab. It has 20 direct square calls and 10 direct cube calls. The path analysis tab has 148 and 99. These two examples need different inputs.
- `inputs/grades.txt` starts with the number of marks (1 to 100), followed by that many marks from 0 to 100. The pass mark is 50.
- `inputs/rectangle.txt` gives two opposite corners as `x1 y1 x2 y2`. Use integers from -1000 to 1000. The corners (7, 1) and (3, 4) give width 4, height 3, area 12 and perimeter 14.

To build a C example separately on Linux, run the commands below. For the other program, replace `grades` with `rectangle` in each command.

```sh
gcc -std=c11 -O0 -c grades.c -o grades.o
g++ -std=c++17 -O0 grades.o profiler.cpp -o grades
./grades < inputs/grades.txt
```

## Read the results

| File | What to look for |
| --- | --- |
| event_log.txt | Elapsed nanoseconds, event, caller and function. ROOT marks the start and end of main. |
| path_profile.txt | One row for each observed path from main to a leaf, with its frequency. |
| function_times.txt | Calls and total inclusive and exclusive time for each function, in nanoseconds. |
| output.txt | The normal result printed by the program. |

The three profiler files use tabs between columns. A leaf is an invocation with no instrumented child calls. For example, `main -> f2 -> cube` occurs four times in the demo because f2 runs once, loops twice and calls cube twice per iteration.

### Why keep the whole path?

In the rectangle run, `length` calls `magnitude` four times. The caller and callee are identical in all four calls. The full paths show where those calls started.

| Path | Count |
| --- | ---: |
| main → area → length → magnitude | 2 |
| main → perimeter → length → magnitude | 2 |

The workbook uses numbers to label paths. This profiler uses the names on the stack as the path key, so it can handle another program without a list of predefined IDs.

## Instrument another program

1. Include `profiler.h`. Add `enterFunction(__func__);` at the start of each measured function.
2. Calculate the result, then add `exitFunction(__func__);` before returning. Every entry needs a matching exit. Keep child calls inside the markers.
3. In main, call `saveProfile()` once after the final exit. It returns 1 on success and 0 on error.
4. Compile the program with `profiler.cpp` as shown above. For C, compile the C file with GCC and link with G++.

The profiler keeps events in memory. It uses a stack to reconstruct calls after the measured code finishes. Inclusive time is the end time minus the start time. Exclusive time subtracts the inclusive times of the immediate children. These examples assume one thread, ordinary functions and no recursion. Only marked calls appear. The measured part of main excludes reading the input, printing the answer and writing reports. The clock and event recording add overhead, especially for very short functions.

Course references: Sheet 3 (path analysis, Event_Log and C Code For Path Profiling), Tutorial 3 on profiling, and Lecture 4 on block profiling.
