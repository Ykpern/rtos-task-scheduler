# RTOS Task Scheduler Simulator

[![Tests](https://github.com/Ykpern/rtos-task-scheduler/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/rtos-task-scheduler/actions/workflows/tests.yml)

Periodic tasks compete for limited CPU time, and missed deadlines reveal whether a schedule fits the workload. This simulation compares fixed-priority execution with earliest-deadline-first accounting.

## How it works

The core schedules periodic jobs over bounded ticks using configured priorities. The independent EDF scheduler releases jobs at period boundaries, selects the earliest deadline, completes execution one tick at a time and counts missed deadlines and queued jobs.

### Earliest-deadline-first tick simulation

The EDF experiment releases periodic jobs, discards missed deadlines and executes the earliest ready deadline one tick at a time.

```mermaid
flowchart TD
    A["Periodic task specifications and tick limit"] --> B["Initialize ready queue and counters"]
    B --> C{"Simulation ticks remain?"}
    C -->|No| L["Report completed, missed, pending and utilization"]
    C -->|Yes| D["Count and remove overdue jobs"]
    D --> E["Release tasks at period boundaries"]
    E --> F{"Ready work available?"}
    F -->|No| G["Record idle tick"]
    F -->|Yes| H["Choose smallest deadline"]
    H --> I["Execute one unit and decrement remaining cost"]
    I --> J{"Job completed?"}
    J -->|Yes| K["Remove job and increment completion"]
    J -->|No| M["Retain job in ready set"]
    G --> C
    K --> C
    M --> C
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/rtos-task-scheduler.git
cd rtos-task-scheduler
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`tasks` specifies name, period, cost and priority; `ticks` bounds simulation time.

| Field | Shape in the fixture |
| --- | --- |
| `ticks` | integer |
| `tasks` | array (2 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "ticks": 12,
  "tasks": [
    {
      "name": "a",
      "period": 4,
      "cost": 1,
      "priority": 0
    },
    {
      "name": "b",
      "period": 6,
      "cost": 2,
      "priority": 1
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `missed_total` | Core missed deadline count | `0` |
| `engineering_analysis.missed` | EDF missed deadlines | `0` |
| `engineering_analysis.utilization` | Fraction of EDF ticks executing a task | `0.5833333333333334` |

The `engineering_analysis` section comes from `deadline_scheduler.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Raise one task's execution cost until periods overlap and compare missed deadlines across policies.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`priority_scheduler.py`](priority_scheduler.py) | Run priority scheduling. |
| [`scheduler_simulation.py`](scheduler_simulation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`deadline_scheduler.py`](deadline_scheduler.py) | Run earliest-deadline-first replay. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `deadline_scheduler.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_deadline_scheduler.py`](test_deadline_scheduler.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['missed'], 0)
self.assertEqual(len(report['trace']), 12)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_priority_scheduler.py
python test_scheduler_simulation.py
python test_server.py
python test_deadline_scheduler.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

This is a discrete single-CPU simulator, not an RTOS kernel; no interrupts, hardware timing, overhead or certification is modelled.
