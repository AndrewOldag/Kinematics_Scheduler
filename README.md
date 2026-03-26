# Kinematics Imaging Scheduler

A Streamlit app that generates optimized lab schedules for root kinematics imaging experiments. Given your experimental conditions, time points, replicates, and working hours, it figures out when to do every root transfer and when each chamber goes on a microscope — minimizing the number of chambers needed and keeping microscopes busy.

---

## What the experiment looks like

Each sample is a single root. For every combination of (condition × time point × replicate), the workflow is:

1. **Setup (manual, ~10 min):** Transfer a root onto an agar pad and mount it in an imaging chamber. You can only do one at a time.
2. **Incubation (variable):** The chamber sits on a shelf for the target time point duration (0 h, 2 h, 8 h, 24 h, etc.).
3. **Imaging (automated, ~30 min):** Place the chamber on a free microscope. The microscope runs unattended — you do not need to stay.
4. **Done:** Remove the chamber, clean it, return it to the pool for reuse.

The key constraints the scheduler must respect:

| Resource | Occupied during | Released after |
|---|---|---|
| You (operator) | Setup only | Setup complete |
| Chamber | Setup → end of imaging | Imaging complete |
| Microscope | Imaging only | Imaging complete |

---

## Features

### Scheduling algorithm
- **Score-based optimizer** (adapted from a reference notebook): for each sample, every valid `(setup_start, microscope)` combination is scored and the best is committed. Greedy "first available slot" approaches are not used.
- **Fewest-candidates-first ordering:** samples with the tightest scheduling constraints get placed first, so they are not crowded out by easier samples.
- **Batch setup support:** if you start a new root transfer immediately after finishing one (no gap), you are already at the bench. Each additional transfer in a back-to-back session costs only the batch setup duration (default 1 min) rather than the full setup duration (default 10 min). The scheduler actively rewards clustering setups to take advantage of this.
- **Soft preferred-hours penalty:** setups scheduled before 10:00 AM, between 6:00–7:00 PM, or after 10:00 PM receive a score penalty. The scheduler avoids those windows when possible but will still use them if there is no other option.
- **Randomized mode:** tries multiple random sample orderings (up to a configurable number of attempts) and keeps the best result — useful for preventing time-of-day confounds with time point.

### Outputs
- **Gantt chart** (chamber timeline and microscope timeline)
- **Summary metrics:** total roots, chambers required, experiment duration, scope utilization
- **Chronological task list:** only the things you actually need to do (setups and microscope placements)
- **Detailed schedule table** (sortable, filterable)
- **`.ics` calendar export** — import directly into Google Calendar with reminders

---

## Configuration (sidebar)

| Setting | What it controls |
|---|---|
| Experiment name | Used in calendar event titles |
| Start date | Anchor date for the schedule |
| Timezone | Used in the `.ics` export |
| Working hours | Which days are available, and what time windows. Supports multiple non-contiguous blocks per day (e.g. skip lunch). Three days are configurable: day before (setups only), experiment day (setups + imaging), and day after (imaging only, for 16 h/24 h time points). |
| Conditions | Add/remove/rename experimental conditions |
| Time points (h) | Add/remove incubation durations |
| Replicates | Number of replicates per condition × time point |
| Microscopes available | How many microscopes are in the pool (1–8) |
| Setup duration (min) | Time for the first root transfer in a session |
| Batch setup duration (min) | Time for each additional transfer when already at the bench back-to-back |
| Imaging duration (min) | How long each microscope session runs |
| Incubation tolerance (min) | How far an actual imaging start can deviate from the target incubation time before a sample is dropped |
| Randomize imaging times | Shuffle setup order to prevent time-of-day confounds |
| Attempts | How many random orderings to try in randomized mode |

---

## Installation

```bash
pip install -r requirements.txt
streamlit run app.py
```

Python 3.9+ recommended.

---

## Sample ID format

```
{Condition}-{TimePoint}h-R{Replicate}
```

Examples: `CTL-0h-R1`, `DRT-2h-R2`, `CON-24h-R4`

Condition names are abbreviated to their first 3 characters (uppercase).

---

## Notes on multi-day experiments

- **16 h / 24 h time points** require enabling "Imaging available day after" in the working hours section. Without it, those time points will be flagged as infeasible.
- **Day-before setups** (for 24 h time points where you want imaging to start early on experiment day) can be enabled with "Available for transfers (setups only)."
- Imaging that starts within working hours is allowed to run past the end of working hours — it is automated and requires no attendance.
