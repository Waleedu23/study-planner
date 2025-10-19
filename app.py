# app_study_planner.py
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(page_title="Student Study Planner", layout="wide", page_icon="📚")

# -------------------- Session State --------------------
if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame(columns=["subject", "diff", "deadline", "hours", "done"])

# -------------------- Utility Functions --------------------
def calculate_schedule(total_hours):
    today = datetime.now().date()
    scores = []
    for _, row in st.session_state.df.iterrows():
        score = row["diff"]
        if pd.notna(row["deadline"]):
            days_left = max((row["deadline"].date() - today).days, 0)
            score += max(1, min(5, 7 - days_left * 0.5))
        scores.append(score)
    st.session_state.df["pri"] = scores
    total_score = sum(scores)
    st.session_state.df["hours"] = (
        (st.session_state.df["pri"] / total_score) * total_hours if total_score > 0 else 0
    )

def generate_schedule(day_type):
    if st.session_state.df.empty:
        st.warning("No subjects added.")
        return pd.DataFrame(columns=["Start", "End", "Activity", "Minutes"])

    now = datetime.now()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_day = today + timedelta(days=1)

    # Fixed time blocks
    fixed_blocks = [
        (today.replace(hour=0), today.replace(hour=7), "💤 Sleep"),
        (today.replace(hour=7), today.replace(hour=8), "🌅 Morning Routine + Breakfast"),
        (today.replace(hour=12, minute=30), today.replace(hour=13), "🍽 Lunch"),
        (today.replace(hour=20, minute=30), today.replace(hour=21), "🍽 Dinner"),
        (today.replace(hour=23), today.replace(hour=23, minute=59), "🎮 Leisure / Relax"),
    ]

    if day_type == "College":
        fixed_blocks.insert(2, (today.replace(hour=8), today.replace(hour=17, minute=30), "🏫 College / Classes"))
        study_start = today.replace(hour=18)
        study_end = today.replace(hour=23)
        total_study_hours = 5
    elif day_type == "Exam":
        study_start = today.replace(hour=8)
        study_end = today.replace(hour=23)
        total_study_hours = 10
    else:  # Holiday
        study_start = today.replace(hour=9)
        study_end = today.replace(hour=22)
        total_study_hours = 7

    busy_slots = [(start, end) for start, end, _ in fixed_blocks]
    calculate_schedule(total_study_hours)

    # Sort subjects by priority
    subjects = st.session_state.df.sort_values("pri", ascending=False).to_dict("records")

    # Schedule builder
    blocks = fixed_blocks.copy()
    current = study_start
    subj_idx = 0
    STUDY_MIN = 50
    BREAK_MIN = 10

    def is_busy(t):
        return any(start <= t < end for start, end in busy_slots)

    def next_free(t):
        for start, end in busy_slots:
            if start <= t < end:
                return end
        return t

    while current < study_end and subj_idx < len(subjects):
        if is_busy(current):
            current = next_free(current)
            continue

        subj = subjects[subj_idx]
        remaining_min = max(0, int(round(subj["hours"] * 60)))
        if remaining_min == 0:
            subj_idx += 1
            continue

        session_min = min(STUDY_MIN, remaining_min)
        session_end = current + timedelta(minutes=session_min)

        # Check for overlap with busy slots
        overlap = False
        for b_start, b_end in busy_slots:
            if current < b_end and session_end > b_start:
                session_end = b_start
                session_min = int((session_end - current).total_seconds() // 60)
                overlap = True
                break

        if session_min > 0:
            blocks.append((current, session_end, subj["subject"]))
            current = session_end
            subj["hours"] -= session_min / 60.0
            if subj["hours"] <= 0:
                subj_idx += 1

            # Add break if time allows
            break_end = current + timedelta(minutes=BREAK_MIN)
            if break_end <= study_end and not is_busy(current):
                blocks.append((current, break_end, "BREAK"))
                current = break_end
        else:
            current += timedelta(minutes=5)

    # Fill remaining gaps
    blocks.sort(key=lambda x: x[0])
    final_schedule = []
    for i, (start, end, label) in enumerate(blocks):
        if i > 0 and blocks[i - 1][1] < start:
            gap_start = blocks[i - 1][1]
            gap_end = start
            final_schedule.append({
                "Start": gap_start.strftime("%I:%M %p"),
                "End": gap_end.strftime("%I:%M %p"),
                "Activity": "🕒 Idle",
                "Minutes": int((gap_end - gap_start).total_seconds() // 60),
            })
        final_schedule.append({
            "Start": start.strftime("%I:%M %p"),
            "End": end.strftime("%I:%M %p"),
            "Activity": label,
            "Minutes": int((end - start).total_seconds() // 60),
        })

    return pd.DataFrame(final_schedule)

# -------------------- Streamlit UI --------------------
st.title("📚 Student Study Planner")
st.markdown("Plan your day efficiently based on subject priority, college hours, and realistic cycles.")

page = st.radio("", ["Add Subjects", "Generate Schedule", "Track Progress"], horizontal=True)

if page == "Add Subjects":
    st.header("➕ Add Subject")
    with st.form("add_subject", clear_on_submit=True):
        name = st.text_input("Subject name")
        diff = st.slider("Difficulty (1=Easy, 5=Hard)", 1, 5, 3)
        deadline = st.date_input("Deadline (optional)", value=None)
        submitted = st.form_submit_button("Add")
        if submitted and name.strip():
            dl = pd.to_datetime(deadline) if deadline else pd.NaT
            st.session_state.df.loc[len(st.session_state.df)] = [name.strip(), diff, dl, 0.0, 0.0]
            st.success(f"Subject added: {name}")

    if not st.session_state.df.empty:
        st.markdown("### 📋 Current Subjects")
        df = st.session_state.df.copy()
        df["deadline"] = df["deadline"].dt.strftime("%Y-%m-%d").fillna("None")
        st.dataframe(df[["subject", "diff", "deadline", "hours", "done"]], use_container_width=True)

elif page == "Generate Schedule":
    st.header("📅 Generate Today's Schedule")
    day_type = st.selectbox("Day Type", ["College", "Exam", "Holiday"])
    if st.button("Generate Schedule"):
        schedule_df = generate_schedule(day_type)
        if not schedule_df.empty:
            st.subheader("🗓️ TODAY'S SCHEDULE")
            st.dataframe(schedule_df, use_container_width=True)
        else:
            st.info("No schedule to display.")

elif page == "Track Progress":
    st.header("✅ Track Progress")
    if st.session_state.df.empty:
        st.info("No subjects yet.")
    else:
        for i, row in st.session_state.df.iterrows():
            col1, col2, col3 = st.columns([3, 4, 2])
            with col1:
                st.markdown(f"**{row['subject']}**")
                st.caption(f"Deadline: {row['deadline'].strftime('%Y-%m-%d') if pd.notna(row['deadline']) else 'None'}")
            with col2:
                progress = min(row["done"] / max(row["hours"], 1), 1.0)
                st.progress(progress)
            with col3:
                hrs = st.number_input(f"Log hours", min_value=0.0, value=0.0, step=0.5, key=f"log_{i}")
                if st.button("Update", key=f"btn_{i}"):
                    st.session_state.df.at[i, "done"] += hrs
                    st.success(f"Added {hrs}h to {row['subject']}")

st.markdown("---")
st.caption("Built for students. Uses Pomodoro-like cycles and realistic daily blocks.")
