# SimPlan

**An adaptive academic planning system powered by mathematical optimization.**

SimPlan is a Python-based academic planning system that transforms course deadlines, estimated academic workload, personal availability, and existing commitments into actionable daily study recommendations.

Rather than filling a student's calendar with rigid study sessions, SimPlan aims to answer three fundamental questions:

- What should I study today?
- How much time should I dedicate to each academic objective?
- Am I on track to meet my upcoming deadlines?

SimPlan combines network-flow optimization, constraint programming, calendar integration, and adaptive workload management to reduce the effort required to plan academic work while preserving the flexibility of everyday student life.

**Project status: Active development — transitioning from a calendar-based scheduling engine to an adaptive academic planning application.**

The underlying optimization engine is functional. Persistent progress tracking, adaptive replanning, and the user-facing application are currently planned development objectives.

---

## Motivation

University students frequently manage multiple courses, overlapping deadlines, examinations, lectures, and personal commitments.

Traditional calendars and task managers help organize these responsibilities but often require students to manually determine:

- How much preparation each assessment requires.
- Which courses deserve immediate attention.
- How to distribute academic workload throughout the week.
- Whether their remaining workload is realistically achievable.
- How to adjust their plans when circumstances change.

SimPlan aims to automate the planning process without unnecessarily controlling the student's time.

The project's primary motivation is to create a practical personal academic planning tool that reduces cognitive overhead and supports consistent preparation throughout a university term.

It also serves as an exploration of applied mathematics, operations research, algorithm design, and software engineering.

## Core Philosophy

SimPlan is built around five principles:

1. **Optimize academic workload, not every minute of the day.**
2. **Provide actionable recommendations rather than rigid schedules.**
3. **Adapt to actual progress and changing circumstances.**
4. **Minimize the amount of manual planning required from the student.**
5. **Distinguish mathematical feasibility from actual academic preparedness.**

The objective is not to maximize the number of hours a student spends studying. It is to help students allocate their available time effectively toward their academic responsibilities.

## Intended User Experience

SimPlan aims to generate a daily academic plan similar to the following:

### Today's Academic Plan

**Recommended study time:** 5 hours  
**Available study capacity:** 6 hours  
**Remaining flexibility:** 1 hour

| Course | Academic objective | Recommended study |
|---|---|---:|
| MATH 237 | Quiz preparation | 2 hours |
| STAT 230 | Midterm preparation | 1.5 hours |
| CO 250 | Assignment preparation | 1.5 hours |
| **Total** | | **5 hours** |

### Existing Commitments

| Commitment | Time |
|---|---|
| STAT 230 Lecture | 9:30 AM–10:20 AM |
| MATH 237 Lecture | 11:30 AM–12:20 PM |
| Gym | 6:00 PM–8:00 PM |

### Suggested Study Windows

| Window | Time |
|---|---|
| Afternoon | 1:30 PM–5:30 PM |
| Evening | 8:45 PM–11:00 PM |

These windows are recommendations rather than mandatory appointments. Actual study targets account for applicable study limits, deadlines, and break requirements.

The student retains control over when and how to complete the recommended workload.

The example above illustrates the intended application experience rather than the current production interface.

## Features

### Currently Implemented

#### Academic Input

- Parse quizzes, assignments, examinations, and other academic tasks from a text-based term file.
- Support dated and recurring academic task definitions.
- Accept estimated study requirements for individual assessments.
- Configure maximum daily study-hour availability.

#### Calendar Integration

- Retrieve existing commitments from Google Calendar.
- Identify occupied intervals and available study windows.
- Attempt to reserve travel buffers around recognized lecture events.
- Check for potentially missing assessment events and provisionally account for their duration.
- Support historical planning simulations.

#### Mathematical Optimization

- Linear programming-based weekly workload allocation.
- Greedy daily study-session placement.
- Integrated mixed-integer programming formulation.
- Network-flow-based workload optimization.
- CP-SAT-based study schedule personalization.
- Deadline-aware study allocation.
- Configurable study-hour limits and break constraints.
- Reporting of scheduled workload and unscheduled demand.

The network-flow approach is the primary candidate for the revised adaptive planning architecture.

#### Visualization

- Command-line scheduling summaries.
- Read-only weekly calendar preview.
- Visualization of existing commitments and proposed study sessions.

The calendar preview remains useful for debugging, validating feasibility, and comparing optimization algorithms.

### Planned Features

#### Adaptive Academic Planning

- Daily study targets for individual academic objectives.
- Course-level aggregation of recommended study hours.
- Suggested study windows around existing commitments.
- Automatic redistribution of unfinished academic workload.
- Reoptimization when availability, deadlines, or remaining work changes.
- Assessment-specific feasibility warnings.
- Workload balancing across upcoming days.
- Planning stability to avoid unnecessary changes.

#### Progress Tracking

- Record actual study time.
- Update estimated remaining workload.
- Mark academic objectives as completed.
- Maintain historical study records.
- Distinguish time spent studying from estimated preparation remaining.

#### Application Interface

- Mobile-friendly daily academic dashboard.
- Weekly workload overview.
- Course and assessment management.
- Progress tracking interface.
- Google Calendar integration.
- Configurable study preferences.

The initial application will prioritize a lightweight, mobile-friendly interface. Native mobile development may be considered later if justified by practical requirements.

## Adaptive Planning Model

Unlike a traditional static scheduler, SimPlan aims to operate as a rolling-horizon planning system.

The academic plan is recalculated as new information becomes available.

For example:

| Day | Original target | Actual study |
|---|---:|---:|
| Monday | 5 hours | 2 hours |
| Tuesday | 5 hours | Pending |
| Wednesday | 5 hours | Pending |
| Thursday | 5 hours | Pending |
| Friday | 5 hours | Pending |

If the student completes only two hours on Monday, SimPlan will update the remaining workload and calculate a revised plan using:

- Remaining academic demand.
- Upcoming assessment deadlines.
- Available study capacity.
- Existing calendar commitments.
- Daily study limits.
- Updated preparation estimates.

Rather than treating missed study sessions as failed calendar appointments, the system treats them as changes to the academic planning problem.

If the remaining workload cannot be completed under the current constraints, SimPlan should explicitly communicate the shortfall.

## Workload and Academic Preparedness

Study duration is an imperfect measure of academic progress.

A student may require less preparation than originally estimated, or may complete the recommended study hours while still struggling with the material.

For this reason, the revised architecture will distinguish between:

| Quantity | Description |
|---|---|
| Estimated workload | Initial estimate of required preparation time |
| Allocated workload | Study time recommended by the optimization engine |
| Actual study time | Time the student has spent studying |
| Remaining workload | Updated estimate of preparation still required |
| Completed objective | An academic task that no longer requires preparation |

Remaining workload will be adjustable rather than determined exclusively by subtracting completed study hours from the original estimate.

This allows the optimization engine to respond to changes in academic understanding without attempting to construct an unreliable mathematical model of learning itself.

## Mathematical Optimization

### Problem Formulation

Let:

- `T` denote the set of academic tasks.
- `D` denote the set of planning days.
- `r_i` denote the remaining study demand for task `i`.
- `x_i,d` denote the study time allocated to task `i` on day `d`.
- `c_d` denote the feasible study capacity of day `d`.

The primary workload completion objective can be expressed as:

```math
\max \sum_{i \in T}\sum_{d \in D} x_{i,d}
```

Subject to task-demand constraints:

```math
\sum_{d \in D} x_{i,d} \leq r_i
\qquad \forall i \in T
```

And daily-capacity constraints:

```math
\sum_{i \in T} x_{i,d} \leq c_d
\qquad \forall d \in D
```

Additional constraints account for:

- Individual task deadlines.
- Intra-day deadline eligibility.
- Existing calendar commitments.
- Maximum daily study hours.
- Continuous-study limits.
- Required breaks.
- Study availability windows.
- Scheduling granularity.

The equations above describe a simplified workload-allocation formulation. Daily aggregate capacity alone is insufficient to guarantee feasibility when tasks have different intra-day deadlines.

The underlying capacity and eligibility model must preserve these timing constraints.

### Network-Flow Optimization

SimPlan's network-flow approach exploits the structure of deadline-constrained workload allocation.

The general process is:

1. Retrieve existing calendar commitments.
2. Determine available study intervals.
3. Calculate feasible study capacity under the applicable constraints.
4. Construct a network representing academic demand and eligible study capacity.
5. Solve the maximum-flow problem.
6. Extract allocated and unscheduled academic workload.
7. Aggregate the solution into daily academic recommendations.

Under the assumptions of the network construction and capacity model, maximum-flow optimization provides an optimal solution to the primary workload completion objective.

This guarantee applies to the mathematical model, not to actual learning outcomes, academic performance, or every possible scheduling preference.

### Secondary Optimization Objectives

Maximizing completed workload does not necessarily produce the most desirable distribution of academic work.

Secondary objectives may include:

- Balancing workload across days.
- Prioritizing academically important assessments during overloaded periods.
- Preserving flexibility before deadlines.
- Respecting preferred study periods.
- Minimizing unnecessary changes to an existing plan.

The project has explored CP-SAT for personalized time-block scheduling.

However, the revised architecture will investigate whether simpler flow-based optimization techniques can satisfy the required secondary objectives with lower computational overhead.

More expensive optimization methods will be retained only where their practical benefits justify their complexity.

### Feasibility and Limitations

A mathematically feasible plan does not guarantee academic success.

Optimization results depend on the accuracy of:

- Estimated preparation requirements.
- Calendar commitments.
- Study availability.
- Task deadlines.
- User-provided progress updates.
- Mathematical assumptions underlying the capacity model.

SimPlan should communicate these limitations rather than present its recommendations as guarantees of academic performance.

## System Architecture

The intended architecture separates academic data, mathematical optimization, persistent state, and the user-facing application.

```mermaid
flowchart TD
    A[Academic Tasks and Deadlines] --> C[Academic State]
    B[Google Calendar Commitments] --> C
    P[Study Preferences and Availability] --> C

    C --> D[Feasible Capacity Calculation]
    D --> E[Network Flow Optimization]
    E --> F[Workload Balancing and Prioritization]
    F --> G[Daily Academic Plan]

    G --> H[Application Dashboard]
    H --> I[Study Progress and Workload Updates]
    I --> C
```

### Architectural Layers

| Layer | Responsibility |
|---|---|
| Academic input | Parse and manage academic tasks and deadlines |
| Calendar integration | Retrieve existing commitments and occupied intervals |
| Academic state | Maintain remaining workload, preferences, and progress |
| Capacity calculation | Determine feasible study availability |
| Optimization engine | Allocate academic workload under constraints |
| Planning layer | Generate daily targets and suggested study windows |
| Application interface | Present recommendations and collect user feedback |
| Persistence | Store academic state and planning history |

The optimization engine remains independent of the user interface so that different application interfaces can use the same planning logic.

## Project Evolution

### Original Approach: Automated Calendar Scheduling

SimPlan originally aimed to generate a complete weekly study calendar containing individual, time-specific study sessions.

The initial implementation combined linear programming for weekly workload allocation with greedy heuristics for daily session placement.

Subsequent development explored:

1. Integrated mixed-integer programming to improve scheduling feasibility.
2. Network-flow optimization to exploit the mathematical structure of the allocation problem.
3. Constraint programming to incorporate personal study preferences and improve schedule quality.

Although these approaches improved the underlying optimization engine, they exposed a more fundamental product limitation: a mathematically optimized calendar is not necessarily the most useful way to manage academic work.

Students frequently experience changing commitments, unexpected workload, variable energy levels, and differences between estimated and actual preparation time.

A rigid calendar can therefore create unnecessary constraints, visual clutter, and repeated manual adjustments.

### Revised Approach: Adaptive Academic Planning

The project is transitioning away from mandatory time-block scheduling toward flexible, adaptive workload recommendations.

| Original Approach | Revised Approach |
|---|---|
| Generate individual study appointments | Generate daily academic targets |
| Optimize exact study-session placement | Optimize feasible workload allocation |
| Present a fully scheduled calendar | Present an actionable academic dashboard |
| Track scheduled study time | Track actual progress and remaining work |
| Regenerate static schedules | Adapt the remaining academic plan |
| Calendar as primary output | Calendar as a source of existing commitments |

The original optimization work is not being discarded.

Instead, the scheduling engine is being repurposed as a feasibility and workload-allocation system that supports a more flexible user experience.

Detailed time-block schedules may remain available as an optional feature or internal validation mechanism.

## Task Input Format

SimPlan currently accepts academic requirements through a text-based term file.

Example:

```text
# Academic tasks

quiz, MATH 237 Quiz, 10:00, hours=3, on=2026-12-29
quiz, STAT 230 Quiz, 12:00, hours=6, on=2027-01-01

assignment, CS 234 Catch-up, 23:59, hours=4, on=2027-01-01
assignment, CO 250 Catch-up, 23:59, hours=4, on=2027-01-01

# Daily study availability

free, days=mon|tue|wed|thu|fri, hours=4
free, days=sat|sun, hours=5
```

The `hours` field specifies the initial estimated preparation requirement for an academic task.

The `free` entries specify maximum daily study hours, excluding breaks.

### Task Priorities

The existing task format does not require a user-entered `priority` field.

The current scheduling system determines urgency using deadlines, remaining workload, and available capacity.

Future versions may introduce an explicit assessment-importance model to improve workload prioritization when academic demand exceeds feasible capacity.

## Main Components

| Module | Responsibility |
|---|---|
| `parser.py` | Parse academic tasks, deadlines, recurrence rules, and availability |
| `gcal.py` | Retrieve Google Calendar commitments |
| `weeky_scheduler_solver.py` | Original linear programming-based weekly allocation |
| `day_scheduler_solver.py` | Original greedy daily session placement |
| `integrated_scheduler_solver.py` | Integrated mixed-integer scheduling formulation |
| `flow_scheduler_solver.py` | Network-flow-based workload optimization |
| `personalized_scheduler_solver.py` | CP-SAT-based schedule personalization |
| `preferences.py` | Study preference configuration |
| `assesment_validator.py` | Assessment calendar validation |
| `cli.py` | Coordinate input, optimization, and output |
| `preview.py` | Generate calendar preview data |
| `web/preview.html` | Display existing commitments and proposed study sessions |

Legacy solver implementations are retained as experimental references and potential benchmarking baselines.

The filenames `weeky_scheduler_solver.py` and `assesment_validator.py` reflect the existing codebase.

## Technology Stack

### Current Technologies

| Technology | Purpose |
|---|---|
| Python | Core application and optimization logic |
| PuLP | Linear and mixed-integer programming |
| NetworkX | Network-flow optimization |
| OR-Tools | Constraint programming and personalization |
| Google Calendar API | Calendar commitment retrieval |
| HTML, CSS, JavaScript | Existing calendar preview |

### Proposed Technologies

| Technology | Purpose |
|---|---|
| FastAPI | Backend application API |
| SQLite | Initial persistent academic state |
| Responsive web interface | Mobile-friendly academic dashboard |
| React Native / Expo | Potential future native mobile application |
| AWS | Potential future cloud deployment |

The proposed stack is intentionally provisional. Additional infrastructure will be introduced only when justified by application requirements.

## Getting Started

### Requirements

- Python environment compatible with the project's dependencies.
- PuLP.
- NetworkX.
- OR-Tools.
- Google Calendar API and OAuth dependencies.
- Google Calendar OAuth credentials.

A reproducible dependency manifest should be finalized as part of the next development phase.

### Google Calendar Configuration

SimPlan retrieves calendar commitments through its existing Google Calendar integration.

OAuth credentials and authentication tokens must be configured locally.

**Never commit `credentials.json`, `token.json`, or other authentication secrets to a public repository.**

Google Calendar will primarily serve as an input source for the revised application rather than a destination for automatically generated study events.

### Running the Current Engine

From the project root:

```bash
python3 -m planner.cli
```

To specify a term file and planning start date:

```bash
python3 -m planner.cli term.example.txt 2026-12-28
```

The current command-line interface retrieves calendar commitments, calculates a proposed academic schedule, reports optimization results, and generates a calendar preview when applicable.

The adaptive dashboard and persistent progress-tracking workflow are not yet implemented.

## Scheduling Constraints

The underlying optimization engine supports the following planning constraints:

| Constraint | Description |
|---|---|
| Planning horizon | Typically seven days |
| Scheduling granularity | 15-minute increments |
| Minimum study session | 15 minutes |
| Maximum continuous study | 90 minutes |
| Required break | 15 minutes after the continuous-study limit |
| Daily study capacity | User-configured |
| Study availability | Configurable through planning preferences |
| Lecture travel buffers | 15 minutes before and after recognized lectures |
| Assessment deadlines | Study allocations must occur before their deadlines |

These constraints describe the internal feasibility model.

They do not imply that the revised application must expose individual 15-minute study sessions to the student.

## Development Roadmap

### Phase 1 — Optimization Engine

- [x] Academic task parsing
- [x] Google Calendar integration
- [x] Linear programming-based allocation
- [x] Greedy daily scheduling
- [x] Integrated mixed-integer programming
- [x] Network-flow-based optimization
- [x] Constraint programming-based personalization
- [x] Historical scheduling simulation
- [x] Calendar preview
- [ ] Formalize network-flow correctness assumptions
- [ ] Expand automated feasibility and regression testing
- [ ] Benchmark optimization approaches against simpler scheduling baselines

### Phase 2 — Adaptive Planning Backend

- [ ] Extract assessment-level daily study allocations
- [ ] Aggregate workload recommendations by course
- [ ] Generate suggested study windows
- [ ] Introduce persistent academic state
- [ ] Track actual study time
- [ ] Support updates to remaining academic workload
- [ ] Reoptimize unfinished work
- [ ] Generate deadline-specific feasibility warnings
- [ ] Introduce workload balancing
- [ ] Improve overloaded-workload prioritization
- [ ] Minimize unnecessary planning changes

### Phase 3 — Application MVP

- [ ] Expose planning functionality through a backend API
- [ ] Develop a responsive daily academic dashboard
- [ ] Display weekly workload recommendations
- [ ] Implement progress updates
- [ ] Implement course and assessment management
- [ ] Integrate calendar commitments into the dashboard
- [ ] Conduct personal testing during an academic term

### Phase 4 — Potential Extensions

- [ ] Automated course-outline parsing
- [ ] Historical workload estimation
- [ ] What-if academic planning simulations
- [ ] Workload analytics
- [ ] Improved study recommendations based on historical data
- [ ] Optional detailed time-block scheduling
- [ ] Native mobile application, if justified
- [ ] Cloud deployment, if required

## Testing and Benchmarking

SimPlan aims to evaluate optimization approaches using both mathematical and practical criteria.

### Mathematical Evaluation

- Total scheduled academic workload.
- Minimum achievable workload shortfall.
- Deadline compliance.
- Constraint satisfaction.
- Correctness of capacity calculations.
- Validity of optimality guarantees.

### Computational Evaluation

- Solver execution time.
- End-to-end planning latency.
- Scalability with increasing academic workload.
- Performance under heavily constrained availability.
- Reoptimization cost.

### Practical Evaluation

- Time required to maintain academic inputs.
- Stability of daily recommendations.
- Frequency of unnecessary planning changes.
- Accuracy of remaining-workload estimates.
- Usefulness during an actual academic term.

The project will retain simpler scheduling approaches as comparison baselines where appropriate.

Mathematical sophistication alone is not sufficient justification for additional algorithmic complexity.

## Known Limitations

- Academic workload estimates depend on user-provided information.
- Study duration does not directly measure understanding or academic preparedness.
- Network-flow optimality depends on the validity of the capacity and eligibility model.
- Secondary optimization objectives may introduce additional computational overhead.
- Lecture detection and travel buffers depend on calendar event recognition.
- Calendar commitments may not fully represent a student's actual availability.
- Scheduling granularity can introduce small rounding effects.
- Persistent progress tracking and adaptive replanning are not yet implemented.
- The revised application interface is still under development.
- The practical effectiveness of the revised workflow has not yet been established through sustained use.

## Project Goals

SimPlan is primarily being developed as a personal academic planning tool and an applied mathematics and software engineering project.

Its success will be measured by its ability to:

- Reduce the effort required to plan academic work.
- Produce feasible and understandable study recommendations.
- Adapt to changing academic requirements.
- Preserve flexibility in everyday student life.
- Demonstrate mathematically sound and computationally efficient optimization techniques.

The project prioritizes practical usefulness, mathematical correctness, and maintainable engineering over unnecessary feature complexity.


