from priority_scheduler import simulate
r = simulate([{'name': 'a', 'period': 2, 'cost': 1, 'priority': 0}], 5)
assert r['timeline'] == ['a', 'idle', 'a', 'idle', 'a'] and r['missed'] == []
print('RTOS tests passed')
