"""Run a periodic-task scheduling workload, quantify per-task execution utilization, deadline misses and idle ratio, and compare against the theoretical demand."""
from collections import Counter
from app import simulate

def run(data):
    tasks = data['tasks']
    ticks = data['ticks']
    if ticks <= 0 or any((t['period'] <= 0 or t['cost'] <= 0 for t in tasks)):
        raise ValueError('Positive scheduling parameters required')
    result = simulate(tasks, ticks)
    execution = Counter(result['timeline'])
    miss = Counter(result['missed'])
    return {'timeline': result['timeline'], 'tasks': [{'name': t['name'], 'execution_ticks': execution[t['name']], 'missed_deadlines': miss[t['name']], 'demand': t['cost'] / t['period']} for t in tasks], 'idle_ratio': execution['idle'] / ticks, 'total_demand': sum((t['cost'] / t['period'] for t in tasks)), 'missed_total': len(result['missed'])}
