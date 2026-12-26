"""Earliest-deadline-first preemptive task analysis."""

def analyze(data):
    ready=[]; completed=0; missed=0; trace=[]
    tasks=data["tasks"]
    for task in tasks:
        if task["period"]<=0 or task["cost"]<=0: raise ValueError("Invalid task")
    for tick in range(data["ticks"]):
        late=[job for job in ready if job["deadline"]<=tick]
        missed+=len(late)
        ready=[job for job in ready if job["deadline"]>tick]
        for t in tasks:
            if tick%t["period"]==0: ready.append({"name":t["name"],"remaining":t["cost"],"deadline":tick+t["period"]})
        if not ready: trace.append(None); continue
        job=min(ready,key=lambda x:(x["deadline"],x["name"]))
        job["remaining"]-=1; trace.append(job["name"])
        if job["remaining"]==0: ready.remove(job); completed+=1
    return {"trace":trace,"completed":completed,"missed":missed,"utilization":sum(x is not None for x in trace)/max(1,len(trace)),
            "pending":len(ready)}
