"""Build the examples, generate missing sample inputs, and check five runs."""
import csv
import os
import subprocess
from collections import Counter
from pathlib import Path

if not __debug__:
    raise SystemExit("Run Python without -O so that the tests are enabled.")

root = Path(__file__).resolve().parent
os.chdir(root)
build = root / "build"
build.mkdir(exist_ok=True)
Path("inputs").mkdir(exist_ok=True)
extension = ".exe" if os.name == "nt" else ""
flags = ["-Wall", "-Wextra", "-O0"]

# Compile the profiler once. Use gcc for C and g++ for C++ and linking.
subprocess.run(["g++", "-std=c++17", *flags, "-c", "profiler.cpp",
                "-o", "build/profiler.o"], check=True)
numbers = build / ("numbers" + extension)
subprocess.run(["g++", "-std=c++17", *flags, "main.cpp", "build/profiler.o",
                "-o", numbers], check=True)
for name in ["grades", "rectangle"]:
    obj = build / (name + ".o")
    subprocess.run(["gcc", "-std=c11", *flags, "-c", name + ".c", "-o", obj], check=True)
    subprocess.run(["g++", obj, "build/profiler.o", "-o", build / (name + extension)], check=True)


def read_table(file):
    with file.open() as data:
        return list(csv.DictReader(data, delimiter="\t"))


def sequence(events):
    return [(e["Event"], e["Caller"], e["Function"]) for e in events]


def check_times(folder, events):
    # Between events, all functions on the stack are active.
    # Only the one on top is doing its own work.
    stack = []
    calls = Counter()
    inclusive = Counter()
    exclusive = Counter()
    previous = 0
    for event in events:
        time = int(event["Time_ns"])
        assert time >= previous
        for function in stack:
            inclusive[function] += time - previous
        if stack:
            exclusive[stack[-1]] += time - previous
        previous = time

        function = event["Function"]
        if event["Event"] == "START":
            assert event["Caller"] == (stack[-1] if stack else "ROOT")
            stack.append(function)
            calls[function] += 1
        else:
            assert event["Event"] == "END" and stack[-1] == function
            stack.pop()
            assert event["Caller"] == (stack[-1] if stack else "ROOT")

    assert not stack and calls["main"] == 1
    assert sum(exclusive.values()) == previous
    times = read_table(folder / "function_times.txt")
    assert {row["Function"] for row in times} == set(calls)
    for row in times:
        f = row["Function"]
        assert int(row["Calls"]) == calls[f]
        assert int(row["Inclusive_ns"]) == inclusive[f]
        assert int(row["Exclusive_ns"]) == exclusive[f]


def test(name, program, sample, expected, answer, event_count):
    source = Path("inputs") / (name + ".txt")
    if not source.exists():
        source.write_text(sample + "\n")
    folder = build / "results" / name
    folder.mkdir(parents=True, exist_ok=True)
    with source.open() as data, (folder / "output.txt").open("w") as output:
        subprocess.run([program], cwd=folder, stdin=data, stdout=output, check=True)
    assert (folder / "output.txt").read_text().strip() == answer, name

    paths = read_table(folder / "path_profile.txt")
    assert len(paths) == len(expected)
    assert {p["Path"]: int(p["Count"]) for p in paths} == expected, name
    events = read_table(folder / "event_log.txt")
    assert len(events) == event_count and int(events[0]["Time_ns"]) == 0
    saved = Path("results") / name / "event_log.txt"
    if saved.exists():
        assert sequence(events) == sequence(read_table(saved)), name
    check_times(folder, events)
    print(f"PASS {name}: {len(paths)} paths, {len(events)} events")


# Same order as the six non-empty paths in the Sheet 3 table.
def counts(a, b, c, d, e, f):
    return {"main -> square": a, "main -> f1 -> square": b, "main -> f2 -> square": c,
            "main -> cube": d, "main -> f1 -> cube": e, "main -> f2 -> cube": f}


test("demo", numbers, "2 1 2 1 2", counts(3, 4, 2, 2, 4, 4), "Total = 66", 46)
test("sheet3", numbers, "99 49 49 6 5", counts(148, 245, 215, 99, 245, 430),
     "Total = 24906710", 2950)
test("sheet3_log", numbers, "10 10 49 6 5", counts(20, 245, 215, 10, 245, 430),
     "Total = 39230", 2516)
test("grades", build / ("grades" + extension), "5\n80 45 50 90 35",
     {"main -> countPassed -> isPass": 5, "main -> average": 1},
     "Passed = 3 of 5\nAverage = 60.00", 16)
test("rectangle", build / ("rectangle" + extension), "7 1 3 4",
     {"main -> area -> length -> magnitude": 2,
      "main -> perimeter -> length -> magnitude": 2},
     "Area = 12\nPerimeter = 14", 22)
