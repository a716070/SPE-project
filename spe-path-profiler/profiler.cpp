#include "profiler.h"
#include <chrono>
#include <fstream>
#include <map>
#include <string>
#include <vector>
using namespace std;

struct Event {
    const char *name;
    bool start;
    long long time;
};

struct Frame {
    string name;
    long long start;
    long long childTime;
    bool hasChild;
};

struct Stats {
    int calls = 0;
    long long inclusive = 0;
    long long exclusive = 0;
};

static vector<Event> events;

static long long nowNs() {
    using namespace chrono;
    return duration_cast<nanoseconds>(steady_clock::now().time_since_epoch()).count();
}

// Only record events while the program runs. Write the files afterwards.
void enterFunction(const char *name) {
    if (events.empty()) events.reserve(4096); // Avoid resizing during the sample runs.
    events.push_back({name, true, nowNs()});
}

void exitFunction(const char *name) {
    events.push_back({name, false, nowNs()});
}

int saveProfile() {
    if (events.empty()) return 0;

    vector<Frame> stack;
    map<string, int> paths;
    map<string, Stats> totals;
    ofstream log("event_log.txt");
    ofstream profile("path_profile.txt");
    ofstream summary("function_times.txt");
    if (!log || !profile || !summary) return 0;

    log << "Time_ns\tEvent\tCaller\tFunction\n";
    for (const Event &e : events) {
        long long time = e.time - events[0].time;
        if (e.start) {
            string caller = stack.empty() ? "ROOT" : stack.back().name;
            log << time << "\tSTART\t" << caller << '\t' << e.name << '\n';
            if (!stack.empty()) stack.back().hasChild = true;
            stack.push_back({e.name, time, 0, false});
        } else {
            if (stack.empty() || stack.back().name != e.name) return 0;
            Frame current = stack.back();

            // A full path ends at a call that made no other calls.
            if (!current.hasChild) {
                string path;
                for (const Frame &f : stack) {
                    if (!path.empty()) path += " -> ";
                    path += f.name;
                }
                paths[path]++;
            }

            long long duration = time - current.start;
            Stats &s = totals[current.name];
            s.calls++;
            s.inclusive += duration;
            s.exclusive += duration - current.childTime;

            stack.pop_back();
            if (!stack.empty()) stack.back().childTime += duration;
            string caller = stack.empty() ? "ROOT" : stack.back().name;
            log << time << "\tEND\t" << caller << '\t' << e.name << '\n';
        }
    }
    if (!stack.empty()) return 0;

    profile << "Path\tCount\n";
    for (const auto &p : paths)
        profile << p.first << '\t' << p.second << '\n';

    summary << "Function\tCalls\tInclusive_ns\tExclusive_ns\n";
    for (const auto &item : totals) {
        const Stats &s = item.second;
        summary << item.first << '\t' << s.calls << '\t'
                << s.inclusive << '\t' << s.exclusive << '\n';
    }
    log.close();
    profile.close();
    summary.close();
    return log && profile && summary;
}
