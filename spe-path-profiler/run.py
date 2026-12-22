"""Build the two examples and check the four supplied test cases."""
import csv
import os
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parent
os.chdir(root)
Path("build").mkdir(exist_ok=True)
Path("inputs").mkdir(exist_ok=True)
extension = ".exe" if os.name == "nt" else ""
numbers = root / "build" / ("numbers" + extension)
grades = root / "build" / ("grades" + extension)

# The second example is compiled as C and then linked to the C++ profiler.
flags = ["-Wall", "-Wextra", "-O0"]
subprocess.run(["g++", "-std=c++17", *flags, "main.cpp", "profiler.cpp", "-o", numbers], check=True)
subprocess.run(["gcc", "-std=c11", *flags, "-c", "grades.c", "-o", "build/grades.o"], check=True)
subprocess.run(["g++", "-std=c++17", *flags, "build/grades.o", "profiler.cpp", "-o", grades], check=True)


def read_table(file):
    with file.open() as data:
        return list(csv.DictReader(data, delimiter="\t"))


def test(name, program, sample, expected, answer):
    source = Path("inputs") / (name + ".txt")
    if not source.exists():
        source.write_text(sample + "\n")
    folder = Path("results") / name
    folder.mkdir(parents=True, exist_ok=True)
    with source.open() as data, (folder / "output.txt").open("w") as output:
        subprocess.run([program], cwd=folder, stdin=data, stdout=output, check=True)
    assert (folder / "output.txt").read_text().strip() == answer, name

    paths = read_table(folder / "path_profile.txt")
    assert {p["Path"]: int(p["Count"]) for p in paths} == expected, name
    events = read_table(folder / "event_log.txt")
    stack = []
    calls = {}
    for event in events:
        function = event["Function"]
        if event["Event"] == "START":
            assert event["Caller"] == (stack[-1] if stack else "ROOT")
            stack.append(function)
            calls[function] = calls.get(function, 0) + 1
        else:
            assert event["Event"] == "END" and stack[-1] == function
            stack.pop()
            assert event["Caller"] == (stack[-1] if stack else "ROOT")
    assert not stack
    times = read_table(folder / "function_times.txt")
    assert {row["Function"]: int(row["Calls"]) for row in times} == calls
    assert all(0 <= int(row["Exclusive_ns"]) <= int(row["Inclusive_ns"]) for row in times)
    assert sum(int(row["Exclusive_ns"]) for row in times) == int(events[-1]["Time_ns"])
    print(f"PASS {name}: {len(paths)} paths, {len(events)} events")


# Same order as the six non-empty paths in the Sheet 3 table.
def counts(a, b, c, d, e, f):
    return {"main -> square": a, "main -> f1 -> square": b, "main -> f2 -> square": c,
            "main -> cube": d, "main -> f1 -> cube": e, "main -> f2 -> cube": f}


test("demo", numbers, "2 1 2 1 2", counts(3, 4, 2, 2, 4, 4), "Total = 66")
test("sheet3", numbers, "99 49 49 6 5", counts(148, 245, 215, 99, 245, 430), "Total = 24906710")
test("sheet3_log", numbers, "10 10 49 6 5", counts(20, 245, 215, 10, 245, 430), "Total = 39230")
test("grades", grades, "5\n80 45 50 90 35",
     {"main -> countPassed -> isPass": 5, "main -> average": 1},
     "Passed = 3 of 5\nAverage = 60.00")
