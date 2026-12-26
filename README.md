# RTOS Task Scheduler Simulator

Periodic tasks compete for limited CPU time, and missed deadlines reveal whether a schedule fits the workload. This simulation compares fixed-priority execution with earliest-deadline-first accounting.

[![Tests](https://github.com/Ykpern/rtos-task-scheduler/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/rtos-task-scheduler/actions/workflows/tests.yml)

## Release time is not deadline time

The core schedules periodic jobs over bounded ticks using configured priorities. The independent EDF scheduler releases jobs at period boundaries, selects the earliest deadline, completes execution one tick at a time and counts missed deadlines and queued jobs.

A periodic job becomes runnable at its release; EDF selects a ready job by absolute deadline, while fixed priority chooses by configured rank. Zero misses in a bounded trace is not a general real-time schedulability proof.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`priority_scheduler.py`](priority_scheduler.py) | Run priority scheduling | `simulate` |
| [`scheduler_simulation.py`](scheduler_simulation.py) | Deadline and utilization report (scenario orchestration) | `base_run`, `run` |
| [`deadline_scheduler.py`](deadline_scheduler.py) | Run earliest-deadline-first replay | `analyze` |

## Periodic tasks across twelve ticks

Two example tasks release every four and six ticks with execution costs one and two. Both scheduler replays record zero missed deadlines; nominal utilization is about 0.5833.

`tasks` specifies name, period, cost and priority; `ticks` bounds simulation time.

Input from [`examples/scenario.json`](examples/scenario.json):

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

| Measurement | Result | Report field |
| --- | --- | --- |
| Core missed deadline count | `0` | `missed_total` |
| EDF missed deadlines | `0` | `engineering_analysis.missed` |
| Fraction of EDF ticks executing a task | `0.5833333333333334` | `engineering_analysis.utilization` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/rtos-task-scheduler.git
cd rtos-task-scheduler
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Raise one task's execution cost until periods overlap and compare missed deadlines across policies.

## Model assumptions and limits

This is a discrete single-CPU simulator, not an RTOS kernel; no interrupts, hardware timing, overhead or certification is modelled.

## Algorithm verification

[`test_deadline_scheduler.py`](test_deadline_scheduler.py) checks the sample invariants, including:

```python
self.assertEqual(report['missed'], 0)
self.assertEqual(len(report['trace']), 12)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_priority_scheduler.py
python test_scheduler_simulation.py
python test_server.py
python test_deadline_scheduler.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
