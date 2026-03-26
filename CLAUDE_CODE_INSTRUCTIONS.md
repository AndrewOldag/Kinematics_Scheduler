# Kinematics Imaging Scheduler — Streamlit App

## Overview

Build a Streamlit app that generates an optimized lab schedule for root kinematics imaging experiments. The user transfers plant roots to agar pads in imaging chambers, waits a specified incubation time, then images them on a microscope for 30 minutes. The app must schedule all tasks, minimize chamber usage, respect human single-tasking constraints, and export the full schedule as an `.ics` file for Google Calendar import.

---

## Experimental Workflow (CRITICAL — understand this before coding)

Each **sample** is a unique root. Every combination of (time point × condition × replicate) is its own independent sample.

### Per-sample lifecycle:

1. **SETUP (10 minutes, manual):** Transfer a root onto an agar pad, mount it in an imaging chamber. The user can only do ONE setup at a time. No overlapping setups.
2. **INCUBATION (variable duration):** The chamber sits on a shelf (NOT on a microscope). The root incubates on the agar for the time point duration. For a "2hr" time point, the root sits for 2 hours. For "0hr," there is no incubation — go straight to imaging.
3. **IMAGING (30 minutes, unattended):** Place the chamber on an available microscope. Imaging runs for 30 minutes. The user does NOT need to attend — microscopes run autonomously. Placing the chamber on the microscope is near-instantaneous and does not count as a manual task.
4. **DONE:** Chamber is removed, cleaned (negligible time), and returned to the available pool for reuse.

### Resource occupancy:

| Resource    | Occupied during           | Freed after       |
|-------------|---------------------------|-------------------|
| **User**    | Setup only (10 min)       | Setup complete    |
| **Chamber** | Setup through end of imaging (setup + incubation + imaging) | Imaging complete |
| **Microscope** | Imaging only (30 min)  | Imaging complete  |

---

## Scheduling Constraints

### Hard constraints (must never be violated):
1. **Single-tasking:** The user can only perform one setup at a time. No two setups may overlap. There must be zero overlap — one setup must fully finish before the next begins.
2. **8 microscopes max:** At most 8 imaging sessions can run simultaneously.
3. **Chamber reuse:** A chamber cannot be assigned to a new sample until its current sample finishes imaging. Track chamber availability over time.
4. **Imaging timing:** For a time point of X hours, imaging must start exactly X hours after setup completion. For 0hr, imaging starts immediately after setup.
5. **Working hours:** All USER ACTIONS (setups) must fall within the user-specified working hours. Imaging that was started within working hours may extend past the end of working hours (since it's unattended). However, no new setups should be scheduled outside working hours.

### Optimization goals (in priority order):
1. **Minimize total chambers needed.** This is the primary optimization target. Calculate the minimum number of chambers required given the schedule. Reuse chambers as aggressively as possible.
2. **Keep microscopes busy.** Try to schedule setups so that imaging sessions are spread across available microscopes and keep utilization high.
3. **Minimize total experiment duration within working hours.**

---

## App Interface (Streamlit)

### Sidebar — Experiment Configuration:

1. **Experiment name** (text input, used in calendar event titles)
2. **Experiment start date** (date picker)
3. **Working hours configuration:**
   - For each day of the experiment, allow the user to specify:
     - Whether they are working that day (checkbox)
     - Start time and end time for that day
   - Provide a "quick set" option to apply the same hours to all days
   - The app should estimate how many days the experiment will span and show enough day rows
4. **Conditions** (dynamic list, default: "Control" and "Drought"):
   - User can add/remove conditions
   - Each condition has a name (text input)
5. **Time points** (dynamic list, default: 0, 0.5, 1, 2, 4, 8, 16, 24 hours):
   - User can add/remove time points
   - Each is a number (hours, supports decimals)
6. **Replicates per condition per time point** (number input, default: 2)
7. **Number of available microscopes** (number input, default: 8)
8. **Setup duration** (number input in minutes, default: 10)
9. **Imaging duration** (number input in minutes, default: 30)

### Main Panel — Schedule Output:

1. **Summary statistics:**
   - Total number of samples
   - Minimum chambers required
   - Total experiment duration
   - Microscope utilization percentage
   - Number of distinct setup sessions

2. **Visual timeline:**
   - A Gantt-style chart showing:
     - Each chamber's usage over time (setup → incubation → imaging, color-coded)
     - Microscope occupancy over time
     - User task blocks (setups)
   - Use Plotly or Altair for interactivity

3. **Detailed schedule table:**
   - Columns: Event Time, Action (Setup/Start Imaging/End Imaging), Sample ID, Condition, Time Point, Chamber ID, Microscope ID, Notes
   - Sortable and filterable
   - Color-coded by condition

4. **Human-readable task list:**
   - A chronological list of ONLY the things the user needs to DO (just the setups and placing chambers on microscopes)
   - Format: "9:00 AM — Set up sample CTL-0h-R1 in Chamber C3" and "9:10 AM — Place Chamber C3 on Microscope M2 (imaging starts)"
   - For non-zero time points, also include: "11:10 AM — Place Chamber C3 on Microscope M5 (2hr incubation complete, imaging starts)"

5. **Export button:**
   - Download `.ics` file with all events

---

## Sample ID Convention

Use this format: `{Condition}-{TimePoint}h-R{Replicate}`

Examples:
- `CTL-0h-R1` = Control, 0-hour time point, replicate 1
- `DRT-2h-R2` = Drought, 2-hour time point, replicate 2

Use abbreviations for condition names (first 3 characters, uppercase). If user-specified names are short enough, use the full name.

Chamber IDs: `C1`, `C2`, `C3`, ...
Microscope IDs: `M1`, `M2`, `M3`, ..., `M8`

---

## Scheduling Algorithm

### Approach:

Use a greedy scheduling algorithm with the following logic:

1. **Generate the full sample list:** All combinations of conditions × time points × replicates.

2. **Sort samples strategically:** Schedule longer incubation time points first. This is because:
   - Longer incubation samples tie up chambers for longer, so starting them early allows their chambers to be freed and reused for later samples.
   - While long-incubation samples are waiting, the user can set up short/zero-incubation samples and image them, recycling those chambers.

3. **Schedule each sample:**
   - Find the next available 10-minute setup slot where the user is free (no overlapping setups) and within working hours.
   - Calculate when imaging must start: setup_end + incubation_time.
   - Verify a microscope is available at imaging start time.
   - Assign a chamber: prefer reusing a chamber that becomes free before this sample's setup time. If no chamber is free, allocate a new one.
   - Record: setup_start, setup_end, imaging_start, imaging_end, chamber_id, microscope_id.

4. **Handle the 0hr special case:** For 0hr time points, imaging starts immediately after setup (imaging_start = setup_end). The user finishes setup, places it on a microscope, and it starts imaging.

5. **Validate:** After scheduling, verify:
   - No setup overlaps
   - No microscope is double-booked
   - No chamber is double-booked
   - All setups are within working hours
   - Imaging starts at the correct time relative to setup

### Important edge case — imaging start must fall when a microscope is free:
If a sample's incubation completes but all 8 microscopes are busy, the imaging must wait until a microscope is free. This is acceptable but should be flagged in the schedule as a delay. Consider this when choosing setup order.

### Important edge case — incubation spans overnight / non-working hours:
If a 16hr or 24hr time point is set up during working hours on Day 1, its imaging time may fall on Day 2. This is fine — but the user needs a setup event AND an imaging-start event, and the imaging-start event should be scheduled within working hours on the appropriate day. If the incubation completes outside of working hours, the imaging must wait until the next working window. Flag this as a note: "Actual incubation time: Xh Ym (extended due to working hours)." Consider this acceptable but warn the user if incubation deviates significantly from the target.

---

## Calendar Export (.ics)

Use the `icalendar` Python library.

### Event types to create:

1. **Setup events (10 min each):**
   - Title: `[ExperimentName] SETUP: {SampleID} → Chamber {ChamberID}`
   - Description: Include condition, time point, replicate number, chamber ID, and what to do
   - Example description: "Transfer root to agar pad. Mount in Chamber C3. Time point: 2hr. This chamber will need to go on a microscope at [specific time]."

2. **Place-on-microscope events (5 min reminder):**
   - For non-zero time points, create a separate event when incubation is complete and the user needs to place the chamber on a microscope
   - Title: `[ExperimentName] IMAGE: {SampleID} | Chamber {ChamberID} → Microscope {MicroscopeID}`
   - Description: "Place Chamber C3 on Microscope M5. Imaging will run for 30 minutes."
   - Set a reminder/alarm 5 minutes before

3. **Imaging-complete events (optional, brief):**
   - Title: `[ExperimentName] DONE: {SampleID} | Free Chamber {ChamberID} & Microscope {MicroscopeID}`
   - Description: "Remove chamber from microscope. Clean Chamber C3 — it is now available for reuse."

### Calendar settings:
- Use the user's specified experiment start date for real calendar dates
- Set appropriate DTSTART and DTEND
- Include VALARM reminders (5 min before for imaging-start events, 2 min before for setup events)
- Set the timezone based on user selection (add a timezone dropdown to the sidebar, default to America/Los_Angeles)

---

## Technical Requirements

- **Python / Streamlit** (latest stable)
- **Dependencies:** `streamlit`, `pandas`, `plotly`, `icalendar`, `pytz`
- **Single file app** (`app.py`) unless complexity demands otherwise; if splitting, keep it to max 3 files
- Use `st.session_state` for managing dynamic lists (conditions, time points)
- Use `st.download_button` for the `.ics` export
- Make sure the app runs with `streamlit run app.py` with no additional setup beyond `pip install`

---

## UI/UX Notes

- Use `st.expander` for the detailed schedule table to keep the page clean
- Use clear color coding: one color per condition throughout (timeline, table, etc.)
- Show a warning if any imaging times deviate from the intended time point
- Show a warning if the experiment requires more chambers than seems reasonable (e.g., > 20)
- Add a "Recalculate Schedule" button rather than auto-recalculating on every input change (to avoid performance issues with many samples)
- Display chamber count prominently — this is the key metric the user cares about optimizing

---

## Testing Checklist

Before considering the app complete, verify these scenarios:

1. **Basic case:** 2 conditions, 2 replicates, all 8 time points = 32 samples. Should schedule without errors.
2. **Chamber reuse:** With 0hr and 0.5hr time points, chambers used for 0hr samples (occupied only 40 min) should be reused for later samples.
3. **Microscope limit:** Schedule 10+ simultaneous imaging requests and verify max 8 run at once.
4. **Working hours:** Set 9 AM–5 PM working hours. Verify no setups are scheduled before 9 AM or after 5 PM. Verify imaging started before 5 PM can run past 5 PM.
5. **Multi-day:** Include 16hr and 24hr time points with 9–5 working hours. Verify imaging events land on the correct subsequent day.
6. **Single time point:** Run with only 1 time point and verify it works.
7. **Export:** Download the .ics file and import into Google Calendar. Verify events appear at correct times with correct titles.
