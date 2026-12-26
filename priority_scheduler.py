def simulate(tasks, ticks):
    jobs = []
    missed = []
    timeline = []
    for t in range(ticks):
        for task in tasks:
            if t % task['period'] == 0:
                jobs.append({'name': task['name'], 'priority': task['priority'], 'left': task['cost'], 'deadline': t + task['period']})
        for job in jobs[:]:
            if job['deadline'] <= t:
                missed.append(job['name'])
                jobs.remove(job)
        if jobs:
            j = min(jobs, key=lambda x: (x['priority'], x['deadline']))
            timeline.append(j['name'])
            j['left'] -= 1
            if j['left'] == 0:
                jobs.remove(j)
        else:
            timeline.append('idle')
    return {'timeline': timeline, 'missed': missed}
if __name__ == '__main__':
    print(simulate([{'name': 'sensor', 'period': 4, 'cost': 1, 'priority': 0}, {'name': 'log', 'period': 6, 'cost': 2, 'priority': 1}], 12))
