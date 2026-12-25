"""Exact maximum completion for the existing one-slot-rest policy."""
from datetime import datetime, timedelta
from math import ceil, floor, isfinite
from dataclasses import dataclass
from collections import defaultdict
import networkx as nx
from planner.weeky_scheduler_solver import Block
from planner.day_scheduler_solver import SchedulePolicy, ScheduleResult, buffered_busy

@dataclass
class FlowResult:
    schedule: ScheduleResult
    optimal: bool
    status: str
    plan: dict
    capacity_before: dict


def solve_flow(occurrences, hours_available, busy, google_events=None,
               policy=None, now=None, days_ahead=14):
    policy = policy or SchedulePolicy()
    policy.validate()
    step = policy.step_minutes
    if policy.rest_minutes != step or policy.min_session_minutes != step:
        raise ValueError('Exact flow requires one-slot rest and minimum session')
    now = now or datetime.now()
    if now.tzinfo is not None:
        now = now.astimezone().replace(tzinfo=None)
    delta = timedelta(minutes=step)
    unit = step / 60
    limit = policy.max_continuous_minutes // step
    days = sorted(hours_available)
    intervals = buffered_busy(busy, google_events, policy)
    required = {}
    for k, occ in enumerate(occurrences):
        if not isfinite(occ.hours) or occ.hours < 0:
            raise ValueError('Invalid required hours')
        required[k] = ceil(occ.hours / unit - 1e-9)
    # Earliest maximum-capacity mask simultaneously maximizes every prefix.
    masks = {}
    capacity_before = {}
    for day in days:
        hours = hours_available[day]
        if not isfinite(hours) or hours < 0:
            raise ValueError('Invalid daily hours')
        budget = floor(hours / unit + 1e-9)
        t = datetime.combine(day, policy.day_start)
        end = datetime.combine(day, policy.day_end)
        selected = []
        streak = 0
        while t + delta <= end and len(selected) < budget:
            free = t >= now and not any(t < b and t + delta > a for a,b in intervals)
            if free and streak < limit:
                selected.append(t)
                streak += 1
            else:
                streak = 0
            t += delta
        masks[day] = selected
        capacity_before[day] = {occ.due: sum(t + delta <= occ.due for t in selected)
                                for occ in occurrences if occ.due.date() == day}
    # Group slots by identical eligible task sets. Integral network flow allocates
    # each group without introducing task-slot binary variables.
    graph = nx.DiGraph()
    source, sink = ('source',), ('sink',)
    graph.add_nodes_from([source, sink])
    rank = {k:r for r,k in enumerate(sorted(required, key=lambda k: (occurrences[k].due,k)))}
    # Among maximum flows, prioritize earlier deadlines, then earlier days.
    scale = sum(required.values()) * max(1,len(days)) + 1
    for k,n in required.items():
        graph.add_edge(source, ('task',k), capacity=n, weight=rank[k]*scale)
    groups = {}
    for d,day in enumerate(days):
        grouped = defaultdict(list)
        for t in masks[day]:
            eligible = tuple(k for k,occ in enumerate(occurrences)
                             if day >= occ.due.date()-timedelta(days=days_ahead)
                             and t+delta <= occ.due and required[k])
            if eligible:
                grouped[eligible].append(t)
        for j,(eligible,slots) in enumerate(grouped.items()):
            node = ('group',d,j)
            groups[node] = slots
            graph.add_edge(node,sink,capacity=len(slots),weight=d)
            for k in eligible:
                graph.add_edge(('task',k),node,capacity=len(slots),weight=0)
    flow = nx.max_flow_min_cost(graph,source,sink)
    placed = defaultdict(list)
    plan = defaultdict(float)
    for node,slots in groups.items():
        cursor = 0
        for k in sorted(required,key=lambda k: rank[k]):
            n = flow.get(('task',k),{}).get(node,0)
            if n:
                placed[k].extend(slots[cursor:cursor+n])
                plan[(slots[0].date(),k)] += n*unit
                cursor += n
    blocks = []
    for k,slots in placed.items():
        for t in sorted(slots):
            if blocks and blocks[-1].occurrence_index == k and blocks[-1].end == t:
                blocks[-1].end = t+delta
            else:
                blocks.append(Block(occurrences[k].name,t,t+delta,k))
    blocks.sort(key=lambda b:b.start)
    unplaced = {k:(n-len(placed[k]))*unit for k,n in required.items() if n>len(placed[k])}
    horizon = datetime.combine(days[-1]+timedelta(days=1),datetime.min.time()) if days else now
    missed = {k:v for k,v in unplaced.items() if occurrences[k].due < horizon}
    pending = {k:v for k,v in unplaced.items() if k not in missed}
    daily = {day:sum(v for (d,k),v in plan.items() if d==day) for day in days}
    return FlowResult(ScheduleResult(blocks,unplaced,missed,pending,daily),True,
                      'PRIMARY_OPTIMAL',dict(plan),capacity_before)
