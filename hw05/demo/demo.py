"""Prepare, run and review isolated HW05 demo attempts on Windows."""

import argparse
import csv
import ctypes
import hashlib
import io
import json
import math
import os
import re
import socket
import sqlite3
import subprocess
import sys
import tarfile
import threading
import time
import xml.etree.ElementTree as ET
from ctypes import wintypes
from datetime import datetime
from pathlib import Path
from statistics import median
from urllib.request import ProxyHandler, build_opener

HW = Path(__file__).resolve().parents[1]
REPO = HW.parent
RUNTIME = REPO.parent / ".runtime"
DEMO = RUNTIME / "demo"
SKILL = HW / "skills/eshop-perf-testing"
BASELINE = "85af3ba875c88283615e22cb108f13e2fccaf0e9"
NO_WINDOW = subprocess.CREATE_NO_WINDOW
PORT = 4445
ACCOUNTS = {"Load": 1250, "Stress": 7500, "Spike": 3000, "Skill": 16}
LABELS = ("01 Login", "02 Search products", "03 Product detail", "04 Add to cart", "05 Checkout")
LISTENERS = {"Load": "Summary Report", "Stress": "Aggregate Report", "Spike": "Response Time Graph"}
INPUT = {"hardware": HW/"evidence/t04/hardware_dxdiag_20261130_102029Z.png",
         "endurance-image": HW/"evidence/t05/Endurance_mid_20261119_124538.png",
         "endurance-html": HW/"results/23120410_Endurance_20261119/index.html"}
SUBMITTED = HW / "evidence/t07/skill-run"


class DemoError(Exception):
    pass


class Memory(ctypes.Structure):
    _fields_ = [("length", wintypes.DWORD), ("load", wintypes.DWORD)] + [
        (name, ctypes.c_ulonglong)
        for name in ("total", "available", "total_page", "available_page", "total_va", "available_va", "reserved")
    ]


def host_status():
    memory = Memory()
    memory.length = ctypes.sizeof(memory)
    idle, kernel, user = (ctypes.c_ulonglong() for _ in range(3))
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)):
        raise DemoError("Cannot measure available RAM")
    if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
        raise DemoError("Cannot measure host CPU")
    return memory.available // 2**20, idle.value, kernel.value + user.value


def new_run(scenario):
    path = DEMO / f"{scenario}-{datetime.now():%Y%m%d-%H%M%S-%f}"
    path.mkdir(parents=True)
    return path


def plan(scenario):
    return HW / "plans" / f"23120410_{'Load' if scenario == 'Skill' else scenario}_20261119.jmx"


def thread_groups(scenario):
    if scenario == "Skill":
        return [(2, 5, 30, 0)]
    names = ("num_threads", "ramp_time", "duration", "delay")
    groups = []
    for group in ET.parse(plan(scenario)).iter("ThreadGroup"):
        fields = {child.get("name"): child.text for child in group}
        values = [(fields[f"ThreadGroup.{name}"] or "0").rstrip(")}").split(",")[-1] for name in names]
        groups.append(tuple(map(int, values)))
    if not groups:
        raise DemoError(f"No thread groups in {plan(scenario).name}")
    return groups


def duration(scenario):
    return max(length + delay for _, _, length, delay in thread_groups(scenario))


def tools():
    root = RUNTIME / "tools"
    java = next(iter(sorted((root / "temurin17-jre").glob("*/bin/java.exe"))), None)
    jar = root / "apache-jmeter-5.6.3/bin/ApacheJMeter.jar"
    if java is None or not jar.is_file():
        raise DemoError("Missing Temurin 17 or JMeter 5.6.3 under ../.runtime/tools. See hw05/Load_Plan.md.")
    return java, jar


def port_free():
    with socket.socket() as probe:
        probe.settimeout(0.5)
        if probe.connect_ex(("127.0.0.1", 3000)) == 0:
            raise DemoError("TCP 3000 is occupied. Stop the service you started or run stop for an owned demo Node.")


def check_ram():
    available, _, _ = host_status()
    if available < 1536:
        raise DemoError(f"Only {available} MiB available. Free RAM before trying again (minimum 1536 MiB).")
    return available


def check():
    java, jar = tools()
    port_free()
    available = check_ram()
    checks = new_run("Check")
    node = subprocess.check_output(["node", "--version"], text=True).strip()
    java_version = subprocess.run([str(java), "-version"], capture_output=True, text=True, check=True).stderr
    if "Temurin" not in java_version or not re.search(r'version "17[."]', java_version):
        raise DemoError("Wrong Java. Use the Temurin 17 installation under ../.runtime/tools.")
    version = subprocess.run([str(java), "-Xmx384m", "-jar", str(jar), "-v", "-j", str(checks/"jmeter.log")],
                             cwd=checks, capture_output=True, text=True, check=True)
    if not re.search(r"\b5\.6\.3\b", version.stdout + version.stderr):
        raise DemoError("Wrong JMeter version.")
    print(f"Windows hostname: {socket.gethostname().upper()} | Demo name: tranquocvy")
    print(f"Node {node} | JMeter 5.6.3 | {java_version.splitlines()[0]} | TCP 3000 free | RAM {available} MiB")
    total = 0
    for scenario in LISTENERS:
        seconds = duration(scenario)
        total += seconds
        print(f"{scenario}: {seconds} seconds including ramp/delay | groups (VU, ramp, duration, delay): {thread_groups(scenario)}")
    print(f"Task 1 live load total: {total} seconds ({total//60}:{total%60:02d})")


def snapshot(db):
    with sqlite3.connect(db.as_uri() + "?mode=ro", uri=True) as connection:
        return {
            "roles": dict(connection.execute("SELECT role, COUNT(*) FROM users GROUP BY role")),
            "products": [row[0] for row in connection.execute("SELECT id FROM products ORDER BY id")],
            "orders": connection.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
            "locks_or_attempts": connection.execute("SELECT COUNT(*) FROM users WHERE login_attempts IS NOT 0 OR locked_until IS NOT NULL").fetchone()[0],
            "fixture_users": connection.execute("SELECT COUNT(*) FROM users WHERE role='user' AND email LIKE '%@hw05.example.test'").fetchone()[0],
            "quick_check": connection.execute("PRAGMA quick_check").fetchone()[0],
        }


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def state(scenario):
    pointer = DEMO / f"{scenario}.json"
    if not pointer.is_file():
        raise DemoError(f"No {scenario} attempt. Run prepare {scenario} first.")
    record = json.loads(pointer.read_text(encoding="utf-8"))
    return Path(record["dir"]), record["node_pid"]


def owned_node(run, pid):
    # Require both the exact PID and the attempt's absolute server.js path.
    query = f"(Get-CimInstance Win32_Process -Filter 'ProcessId = {pid}').CommandLine"
    command_line = subprocess.check_output(["pwsh", "-NoProfile", "-Command", query], text=True, creationflags=NO_WINDOW)
    return str(run / "backend/server.js").lower() in command_line.lower()


def stop(scenario):
    run, pid = state(scenario)
    if owned_node(run, pid):
        subprocess.run(["pwsh", "-NoProfile", "-Command", f"Stop-Process -Id {pid} -ErrorAction Stop"],
                       check=True, creationflags=NO_WINDOW)
        print(f"Stopped demo Node PID {pid}. Kept {run.name}.")
    else:
        print(f"Demo Node PID {pid} already stopped. Kept {run.name}.")


def prepare(scenario):
    tools()
    check_ram()
    port_free()
    groups = thread_groups(scenario)
    # Hundredths of seconds, using integer division to avoid floating-point ceilings.
    cycle = 138 if scenario in ("Stress", "Spike") else 460
    budget = sum(vu * ((length * 100 + cycle - 1) // cycle + 1) for vu, _, length, _ in groups)
    accounts = ACCOUNTS[scenario]
    with (HW / "data/load-credentials.csv").open(newline="", encoding="utf-8") as stream:
        rows = sum(1 for _ in csv.DictReader(stream))
    if not budget <= accounts <= rows:
        raise DemoError(f"Credentials: need {budget}, selected {accounts}, file has {rows}.")
    run = new_run(scenario)
    backend = run / "backend"
    backend.mkdir()
    names = ("server.js", "database.js", "package.json", "package-lock.json")
    archive = subprocess.check_output(["git", "archive", "--format=tar", BASELINE, *(f"backend/{name}" for name in names)], cwd=REPO)
    with tarfile.open(fileobj=io.BytesIO(archive)) as package:
        for name in names:
            with package.extractfile(f"backend/{name}") as source:
                (backend/name).write_bytes(source.read())
    server = backend / "server.js"
    source = server.read_bytes()
    needle = b"app.listen(PORT, () => {"
    if source.count(needle) != 1:
        raise DemoError("Unexpected backend listen call.")
    server.write_bytes(source.replace(needle, b'app.listen(PORT, "127.0.0.1", () => {'))
    deps = RUNTIME / "T01/backend"
    env = {**os.environ}
    env.pop("NODE_PATH", None)
    if (deps/"node_modules/sqlite3").is_dir() and all(
        (deps/name).read_bytes().replace(b"\r\n", b"\n") == (backend/name).read_bytes().replace(b"\r\n", b"\n")
        for name in names[2:]
    ):
        env["NODE_PATH"] = str(deps / "node_modules")
    else:
        with (run/"npm-ci.log").open("wb") as output:
            print("Installing dependencies for the isolated backend. See npm-ci.log if it fails.", flush=True)
            subprocess.run(["npm.cmd", "ci"], cwd=backend, stdout=output, stderr=subprocess.STDOUT, check=True)
    with (run/"backend.log").open("wb") as output:
        node = subprocess.Popen(["node", str(server)], cwd=backend, env=env, stdout=output,
                                stderr=subprocess.STDOUT, creationflags=NO_WINDOW)
    try:
        print(f"{scenario} | Node PID {node.pid} | provisioning {accounts} synthetic accounts...", flush=True)
        opener = build_opener(ProxyHandler({}))
        for _ in range(60):
            if node.poll() is not None:
                raise DemoError(f"Node exited early, see {run/'backend.log'}")
            try:
                with opener.open("http://127.0.0.1:3000/api/products", timeout=0.5) as response:
                    if response.status == 200 and len(json.load(response)) == 5:
                        break
            except (OSError, ValueError):
                pass
            time.sleep(0.25)
        else:
            raise DemoError("Node did not seed the five products.")
        db = backend / "database.sqlite"
        before = snapshot(db)
        clean = {"roles": {"admin": 1, "user": 1}, "products": [1, 2, 3, 4, 5], "orders": 0,
                 "locks_or_attempts": 0, "fixture_users": 0, "quick_check": "ok"}
        if before != clean:
            raise DemoError(f"Unexpected seed state: {before}")
        command = [sys.executable, str(HW/"data/provision_load_users.py"), "--accounts", str(accounts)]
        if accounts < rows:
            command.extend(["--output", str(run/"credentials.csv")])
        subprocess.run(command, cwd=REPO, check=True)
        after = snapshot(db)
        if after != {**clean, "roles": {"admin": 1, "user": accounts + 1}, "fixture_users": accounts}:
            raise DemoError(f"Unexpected state after provision: {after}")
        write_json(run/"preparation.json", {"before": before, "after": after, "budget": budget, "hostname": socket.gethostname(),
                                            "plan": plan(scenario).name, "sha256": hashlib.sha256(plan(scenario).read_bytes()).hexdigest()})
        write_json(DEMO/f"{scenario}.json", {"dir": str(run), "node_pid": node.pid})
    except BaseException:
        if node.poll() is None:
            node.terminate()
            node.wait()
        raise
    print(f"READY {scenario} | node.exe PID {node.pid} | fixture {accounts} (need {budget}) | products 5 | orders 0 | locks 0")
    print(f"Filter Task Manager by PID {node.pid}, then run {scenario}. Attempt: {run.name}")


def origin(log):
    if log.exists():
        match = re.search(r"^(.{23}) INFO .*: Starting ThreadGroup: 1 :", log.read_text(encoding="utf-8", errors="replace"), re.M)
        if match:
            return round(datetime.strptime(match[1], "%Y-%m-%d %H:%M:%S,%f").timestamp() * 1000)
    return None


def stop_test():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as channel:
        channel.sendto(b"Shutdown", ("127.0.0.1", PORT))


def jtl_rows(path):
    if not path.is_file():
        return []
    raw = path.read_bytes()
    return list(csv.DictReader(raw[:raw.rfind(b"\n")+1].decode("utf-8-sig").splitlines()))


def stress_reason(rows, t0, band):
    def window(start, end):
        return [row for row in rows if t0 + 1000*start <= int(row["timeStamp"]) < t0 + 1000*end]

    def tails(sample):
        values = {label: sorted(int(row["elapsed"]) for row in sample if row["label"] == label) for label in LABELS}
        return {label: times[math.ceil(0.95*len(times))-1] for label, times in values.items() if len(times) >= 10}

    start = 30*band
    first, second = window(start+4, start+11), window(start+11, start+18)
    if all(len(part) >= 20 and sum(row["success"] != "true" for row in part) >= 0.05*len(part)
           for part in (first, second)):
        return "Stress: both 7-second windows reached 5% errors."
    if band:
        baseline, p1, p2 = tails(window(4,18)), tails(first), tails(second)
        for label in baseline.keys() & p1.keys() & p2.keys():
            if min(p1[label], p2[label]) >= max(75, 3*baseline[label]):
                return f"Stress: both 7-second p95 windows exceeded the stop threshold for {label}."
    return None


def ps_quote(path):
    return "'" + str(path).replace("'", "''") + "'"


def command_for(scenario, run, java, jar):
    results = run / "results"
    if scenario == "Skill":
        runner = SKILL/"scripts/run_profile.ps1"
        properties = ("@{'hw05.load.threads'=2; 'hw05.load.ramp_seconds'=5;"
                      f" 'hw05.load.duration_seconds'=30; 'hw05.credentials'={ps_quote(run/'credentials.csv')}}}")
        command = (f"& {ps_quote(runner)} -Plan {ps_quote(plan(scenario))} -ResultsDir {ps_quote(results)} "
                   f"-JavaExe {ps_quote(java)} -JMeterJar {ps_quote(jar)} -Properties {properties}")
        return ["pwsh", "-NoProfile", "-NonInteractive", "-Command", "$ErrorActionPreference='Stop'; "+command]
    results.mkdir()
    command = [str(java), "-Xmx384m", "-jar", str(jar), "-n", "-t", str(plan(scenario)),
               "-l", str(results/"run.jtl"), "-j", str(results/"jmeter.log"),
               "-Jjmeterengine.nongui.port=4445", "-Jjmeterengine.nongui.maxport=4445",
               "-Jsummariser.interval=5", "-Jjmeter.save.saveservice.autoflush=true",
               "-Jjmeter.save.saveservice.output_format=csv", "-Jjmeter.save.saveservice.timestamp_format=ms",
               "-Jjmeter.save.saveservice.thread_counts=true", "-Jsampleresult.timestamp.start=true",
               "-Jsample_variables=fixture_product_id,authenticated_user_id,order_id",
               "-Jjmeter.save.saveservice.response_data=false", "-Jjmeter.save.saveservice.response_data.on_error=false",
               "-Jjmeter.save.saveservice.requestHeaders=false", "-Jjmeter.save.saveservice.responseHeaders=false",
               "-Jjmeter.save.saveservice.samplerData=false"]
    if (run/"credentials.csv").is_file():
        command.append(f"-Jhw05.credentials={run/'credentials.csv'}")
    return command


def emit_console(process, path):
    with path.open("w", encoding="utf-8") as output:
        for line in process.stdout:
            output.write(line)
            output.flush()
            # Keep live lines short enough to read beside Task Manager.
            if ("summary" in line and " in " in line) or line.startswith(
                ("Starting standalone", "... end", "Apache JMeter", "openjdk version")
            ):
                print(line.rstrip(), flush=True)


def verify_run(run, scenario):
    results = run / "results"
    rows = jtl_rows(results/"run.jtl")
    if not rows:
        raise DemoError("Zero HTTP samples. Check the console and JMeter logs.")
    counts = {label: sum(row["label"] == label for row in rows) for label in LABELS}
    errors = sum(row["success"] != "true" for row in rows)
    checkouts = {int(row["order_id"]): int(row["authenticated_user_id"]) for row in rows
                 if row["label"] == "05 Checkout" and row["success"] == "true"}
    db = run/"backend/database.sqlite"
    after = snapshot(db)
    with sqlite3.connect(db.as_uri() + "?mode=ro", uri=True) as connection:
        orders = dict(connection.execute("SELECT id, user_id FROM orders"))
    dashboard = json.loads((results/"dashboard/statistics.json").read_text(encoding="utf-8"))
    log = (results/"jmeter.log").read_text(encoding="utf-8", errors="replace")
    result = {"counts": counts, "samples": len(rows), "errors": errors, "checkout_matched": orders == checkouts,
              "orders": len(orders), "max_vu": max(int(row["allThreads"]) for row in rows),
              "rps": dashboard["Total"]["throughput"], "p95_ms": dashboard["Total"]["pct2ResTime"],
              "t0_epoch_ms": origin(results/"jmeter.log"), "sqlite": after}
    write_json(run/"verification.json", result)
    expected_vu = sum(group[0] for group in thread_groups(scenario))
    if (errors or after["locks_or_attempts"] or "End of file:" in log or not all(counts.values())
        or orders != checkouts or after["quick_check"] != "ok" or result["max_vu"] != expected_vu
        or dashboard["Total"]["sampleCount"] != len(rows)):
        raise DemoError(f"Attempt requires review. See {run/'verification.json'} and jmeter.log.")
    print(f"DONE {scenario} | {len(rows)} samples | {result['rps']:.2f} req/s | p95 {result['p95_ms']:.2f} ms | 0 errors | peak {expected_vu} VU")
    print(f"Five labels, {len(orders)} orders matched SQLite (quick_check ok). Run: {run.name}")


def run_test(scenario):
    java, jar = tools()
    check_ram()
    run, pid = state(scenario)
    if (run/"results").exists() or not owned_node(run, pid):
        raise DemoError("Use prepare to make a fresh attempt with its own Node process.")
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        probe.bind(("127.0.0.1", PORT))
    results = run/"results"
    command = command_for(scenario, run, java, jar)
    write_json(run/"command.json", command)
    print(f"LIVE {scenario} | JMeter 5.6.3 CLI | Temurin 17 | heap 384 MiB | Node PID {pid}", flush=True)
    print(f"Scheduled {duration(scenario)} s | groups (VU, ramp, duration, delay): {thread_groups(scenario)}", flush=True)
    process = subprocess.Popen(command, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, encoding="utf-8", errors="replace", creationflags=NO_WINDOW)
    reader = threading.Thread(target=emit_console, args=(process, run/"console.log"), daemon=True)
    reader.start()
    t0, reason = None, None
    previous = host_status()
    cpu_since = ram_since = None
    band = 0
    started = time.monotonic()
    try:
        with (run/"host-resources.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(("epoch_ms", "host_cpu_pct", "available_mib"))
            while process.poll() is None:
                time.sleep(1)
                now = time.monotonic()
                current = host_status()
                cpu = 100 * (1 - (current[1]-previous[1])/max(1, current[2]-previous[2]))
                previous = current
                stamp = round(time.time()*1000)
                writer.writerow((stamp, round(cpu, 2), current[0]))
                file.flush()
                cpu_since = (cpu_since or now) if cpu >= 90 else None
                ram_since = (ram_since or now) if current[0] < 1536 else None
                log = results/"jmeter.log"
                t0 = t0 or origin(log)
                if cpu_since is not None and now-cpu_since >= 10:
                    reason = "Host CPU reached 90% for ten seconds."
                elif ram_since is not None and now-ram_since >= 10:
                    reason = "Available RAM was below 1536 MiB for ten seconds."
                elif t0 and scenario == "Stress" and band < 4 and stamp >= t0 + 1000*(30*band+26):
                    reason = stress_reason(jtl_rows(results/"run.jtl"), t0, band)
                    band += 1
                if not reason and log.exists() and b"End of file:" in log.read_bytes():
                    reason = "Credentials CSV exhausted before schedule end."
                active = results/"run.jtl"
                if not reason and active.exists():
                    with active.open("rb") as stream:
                        stream.seek(max(0, active.stat().st_size - 65536))
                        if re.search(rb",01 Login,(401|403|423),", stream.read()):
                            reason = "Valid fixture login was rejected. Check SQLite and lockout."
                if not reason and now-started > duration(scenario)+90:
                    reason = "Watchdog exceeded the planned duration."
                if reason:
                    stop_test()
                    break
    except KeyboardInterrupt:
        reason = "Operator interrupted the recording."
        stop_test()
    finally:
        try:
            exit_code = process.wait(timeout=35)
        except subprocess.TimeoutExpired:
            process.kill()
            exit_code = process.wait()
        reader.join(timeout=5)
        write_json(run/"execution.json", {"stop_reason": reason, "exit_code": exit_code, "wall_seconds": round(time.monotonic()-started, 2)})
        stop(scenario)
    if reason or exit_code:
        raise DemoError(f"{reason or 'JMeter failed'} | retained logs at {run}.")
    if scenario != "Skill":
        if not jtl_rows(results/"run.jtl"):
            raise DemoError("JMeter emitted zero HTTP samples. See console.log and jmeter.log.")
        with (run/"dashboard-console.log").open("wb") as output:
            subprocess.run([str(java), "-Xmx384m", "-jar", str(jar), "-g", str(results/"run.jtl"),
                            "-o", str(results/"dashboard"), "-j", str(run/"dashboard.log")],
                           cwd=run, stdout=output, stderr=subprocess.STDOUT, check=True, creationflags=NO_WINDOW)
    verify_run(run, scenario)


def show(name):
    if name == "endurance-csv":
        file = HW/"results/23120410_Endurance_20261119_resources.csv"
        with file.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        print("T05 saved resource CSV:", file.name)
        fields = ("elapsed_s", "host_available_mib", "node_working_set_mib", "jmeter_working_set_mib")
        fields = tuple(field for field in fields if field in rows[0])
        print(" | ".join(("timestamp_local", *fields)))
        for row in (rows[0], rows[len(rows)//2], max(rows,key=lambda r: float(r["node_working_set_mib"])), rows[-1]):
            print(" | ".join(row[field] for field in ("timestamp_local", *fields)))
        print("Lowest available RAM during 15-minute plateau: 4013 MiB (see report).")
        return
    if name in INPUT:
        os.startfile(INPUT[name])
        return
    run, _ = state(name)
    if not (run/"verification.json").is_file():
        raise DemoError("A completed demo attempt is required before opening its dashboard.")
    os.startfile(run/"results/dashboard/index.html")


def listener(scenario):
    java, jar = tools()
    run, _ = state(scenario)
    jtl = run/"results/run.jtl"
    if not jtl.is_file():
        raise DemoError("Run the scenario before opening its listener.")
    root = ET.parse(plan(scenario)).getroot()
    subtree = root.find("hashTree/hashTree")
    collector = next(element for element in subtree if element.tag == "ResultCollector" and element.get("testname") == LISTENERS[scenario])
    for element in list(subtree):
        subtree.remove(element)
    subtree.extend((collector, ET.Element("hashTree")))
    filename = collector.find("stringProp[@name='filename']")
    if filename is None:
        filename = ET.SubElement(collector, "stringProp", {"name": "filename"})
    filename.text = str(jtl).replace("\\", "/")
    viewer = run/"listener-only.jmx"
    ET.ElementTree(root).write(viewer, encoding="utf-8", xml_declaration=True)
    subprocess.Popen([str(java), "-Xmx384m", "-jar", str(jar), "-t", str(viewer), "-j", str(run/"jmeter-gui.log")],
                     cwd=run, creationflags=NO_WINDOW)
    print(f"JMeter viewer: click {LISTENERS[scenario]}. Source: {jtl.name} in {run.name}.")


def analyze(kind):
    run = SUBMITTED if kind == "saved" else state("Skill")[0]/"results"
    t0 = origin(run/"jmeter.log")
    if t0 is None:
        raise DemoError("Missing Thread Group time in JMeter log.")
    output = new_run(f"Analysis-{kind}")
    command = [sys.executable, str(SKILL/"scripts/analyze_jtl.py"), "--jtl", str(run/"run.jtl"), "--profile",
               "smoke-load-2vu-30s-ramp5", "--origin-ms", str(t0), "--window", "ramp:0:5", "--window",
               "steady:5:30", "--json-out", str(output/"analysis.json")]
    result = subprocess.run(command, check=True, text=True, encoding="utf-8", capture_output=True)
    (output/"analysis.txt").write_text(result.stdout, encoding="utf-8")
    print(result.stdout, end="")
    write_json(DEMO/f"analysis-{kind}.json", {"dir": str(output)})
    if kind == "live":
        data = json.loads((run.parent/"verification.json").read_text(encoding="utf-8"))
        print(f"SQLite: {data['orders']} matching orders | quick_check={data['sqlite']['quick_check']}")


def compare():
    pointer = DEMO/"analysis-live.json"
    if not pointer.is_file():
        raise DemoError("Run analyze live before comparing.")
    output = Path(json.loads(pointer.read_text(encoding="utf-8"))["dir"])
    result = subprocess.run([sys.executable, str(SKILL/"scripts/compare_baseline.py"), "--baseline",
                             str(SUBMITTED/"t04-load-reference.json"), "--runs", str(output/"analysis.json")],
                            text=True, encoding="utf-8", capture_output=True)
    print(result.stdout, end="")
    (output/"baseline-check.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode != 2 or "profile mismatch" not in result.stdout:
        raise DemoError("Unexpected comparator verdict.")
    print("Expected WARN: one live smoke and a different T04 profile. Comparator exit 2.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("check")
    for verb, callback in (("prepare", prepare), ("run", run_test), ("stop", stop)):
        action = sub.add_parser(verb)
        action.add_argument("scenario", choices=ACCOUNTS)
        action.set_defaults(callback=callback, argument="scenario")
    viewer = sub.add_parser("listener")
    viewer.add_argument("scenario", choices=LISTENERS)
    viewer.set_defaults(callback=listener, argument="scenario")
    screen = sub.add_parser("show")
    screen.add_argument("name", choices=(*INPUT, "endurance-csv", *ACCOUNTS))
    screen.set_defaults(callback=show, argument="name")
    analysis = sub.add_parser("analyze")
    analysis.add_argument("kind", choices=("saved", "live"))
    analysis.set_defaults(callback=analyze, argument="kind")
    sub.add_parser("compare")
    args = parser.parse_args()
    try:
        if args.action == "check":
            check()
        elif args.action == "compare":
            compare()
        else:
            args.callback(getattr(args, args.argument))
    except (DemoError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Demo: {error}\n")


if __name__ == "__main__":
    main()
