# 🎓 Smart Student Study Planner

An intelligent **Streamlit-based study planner** that automatically generates personalized daily study schedules for students.  
It adapts to your **college hours, deadlines, and subject difficulty** to help you study smarter — not harder. 📚

---

## 🚀 Features

✅ **Add Subjects**
- Input subject name, difficulty level (1–5), and optional deadline  
- Automatically calculates study priority and allocates time accordingly  

✅ **Generate Smart Schedule**
- Generates a realistic, hour-by-hour daily plan  
- Adapts based on day type:
  - 🏫 **College Day** – Study 6 PM to 11 PM  
  - 📘 **Exam Day** – Study 8 AM to 11 PM  
  - 🌴 **Holiday** – Study 9 AM to 10 PM  
- Includes balanced time for sleep, meals, breaks, and leisure  

✅ **Track Progress**
- Log hours spent on each subject  
- Visual progress bars show your completion rate per subject  

---

## 🧩 Tech Stack

- **Python 3.x**
- **Streamlit** – interactive web app
- **Pandas** – data manipulation
- **Datetime** – scheduling logic

---

## 🧠 How It Works

1. **Input your subjects** → name, difficulty, and optional deadlines  
2. The planner calculates a **priority score** based on:
   - Difficulty (higher = more hours)
   - Closer deadlines (higher priority)
3. Based on your chosen **day type** (College / Exam / Holiday),  
   it distributes available hours into 50-minute study sessions with breaks.
4. You can then **track your progress** by logging hours after each session.

---

## 🖥️ Run the App Locally

### 1️⃣ Clone the repository
```bash
git clone https://github.com/yourusername/student-study-planner.git
cd student-study-planner
