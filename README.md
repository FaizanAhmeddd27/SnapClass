<div align="center">

# SnapClass

### AI-Powered Smart Attendance System

*Take attendance with a photo. Verify identity with a face. Skip the roll call.*

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.60-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-3ECF8E?style=flat-square&logo=supabase&logoColor=white)](https://supabase.com/)
[![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)](#)

</div>

---

## Overview

**SnapClass** is a Streamlit web app that lets teachers take attendance in seconds — snap a classroom photo or record a few seconds of audio, and let AI do the roll call. Students authenticate with **FaceID**, teachers manage subjects and rosters, and everything is backed by Supabase.

| 👩‍🏫 For Teachers | 🧑‍🎓 For Students |
|---|---|
| Upload a photo → attendance marked automatically | Log in with your face — no passwords to remember |
| Record classroom audio → speakers identified by voice | Enroll once, join subjects via QR code or link |
| Manage subjects, sections, and rosters in one place | Track your own attendance history at a glance |

---

## Tech Stack

| Layer | Technology |
|---|---|
| 🖥️ Framework | Streamlit `1.60` |
| 🗄️ Database | Supabase (PostgreSQL) |
| 👤 Face Recognition | dlib + scikit-learn `SVC` |
| 🎙️ Voice Recognition | Resemblyzer + librosa |
| 🔐 Auth | bcrypt (teachers) · FaceID (students) |
| 🔳 QR Codes | segno |

---

## Features

- 🔀 **Role-based portals** — dedicated flows for teachers and students
- 🔑 **Teacher password auth** — bcrypt-hashed login and registration
- 🪪 **Student FaceID login** — camera-based facial authentication
- 🖼️ **Photo attendance** — upload a classroom photo, AI detects & matches every face
- 🎤 **Voice attendance** — record classroom audio, AI identifies speakers by voice
- 📚 **Subject management** — create subjects with unique codes & sections
- 🔳 **QR code sharing** — generate QR codes and shareable enrollment links
- ⚡ **Auto-enrollment** — `?join-code=XXX` query param enrolls students instantly
- 📊 **Attendance records** — session-by-session summaries for teachers
- 📈 **Student dashboard** — enrolled subjects & personal attendance stats
- 🧬 **Biometric enrollment** — students register face (and optionally voice) on first use

---

## 📁 Directory Structure

```
SnapClass/
├── app.py                           # Main entry point
├── requirements.txt                 # Dependencies
├── .streamlit/secrets.toml          # Supabase credentials
└── src/
    ├── components/
    │   ├── dialog_add_photo.py           # Capture/upload classroom photos
    │   ├── dialog_attendance_results.py  # Review & save attendance
    │   ├── dialog_auto_enroll.py         # Auto-enroll via share link
    │   ├── dialog_create_subject.py      # Create new subject
    │   ├── dialog_enroll.py              # Student enroll via code
    │   ├── dialog_share_subject.py       # QR code & share link
    │   ├── dialog_voice_attendance.py    # Voice attendance recording
    │   ├── footer.py                     # Footer components
    │   ├── header.py                     # Header/branding
    │   └── subject_card.py               # Subject info card
    ├── database/
    │   ├── config.py                     # Supabase client init
    │   └── db.py                         # All CRUD operations
    ├── pipelines/
    │   ├── face_pipeline.py              # Face detection & recognition
    │   └── voice_pipeline.py             # Voice embedding & identification
    ├── screens/
    │   ├── home_screen.py                # Role selection (Student/Teacher)
    │   ├── student_screen.py             # Student FaceID login & dashboard
    │   └── teacher_screen.py             # Teacher auth & dashboard
    └── ui/
        └── base_layout.py               # Global CSS styling
```

---

## 🗄️ Database Schema

<details>
<summary><strong>👩‍🏫 <code>teachers</code></strong></summary>

| Column | Type | Notes |
|---|---|---|
| `teacher_id` | int (PK) | Auto-increment |
| `username` | text | Unique login |
| `password` | text | bcrypt hash |
| `name` | text | Display name |

</details>

<details>
<summary><strong>🧑‍🎓 <code>students</code></strong></summary>

| Column | Type | Notes |
|---|---|---|
| `student_id` | int (PK) | Auto-increment |
| `name` | text | Display name |
| `face_embedding` | float[] | 128-D dlib embedding |
| `voice_embedding` | float[] | 256-D Resemblyzer embedding |

</details>

<details>
<summary><strong>📚 <code>subjects</code></strong></summary>

| Column | Type | Notes |
|---|---|---|
| `subject_id` | int (PK) | Auto-increment |
| `subject_code` | text | Short code (e.g. `CS101`) |
| `name` | text | Full name |
| `section` | text | Section (e.g. `A`) |
| `teacher_id` | int (FK) | Owner teacher |

</details>

<details>
<summary><strong>🔗 <code>subject_students</code></strong></summary>

| Column | Type |
|---|---|
| `student_id` | int (FK) |
| `subject_id` | int (FK) |

</details>

<details>
<summary><strong>📋 <code>attendance_logs</code></strong></summary>

| Column | Type |
|---|---|
| `log_id` | int (PK) |
| `student_id` | int (FK) |
| `subject_id` | int (FK) |
| `timestamp` | timestamptz |
| `is_present` | boolean |

</details>

---

## 🧠 AI Pipelines

### 👤 Face Recognition

```mermaid
flowchart LR
    A[Classroom Photo] --> B[dlib HOG Detector]
    B --> C[128-D Embedding<br/>face_recognition_model_v1]
    C --> D["SVC Classifier<br/>(linear kernel)"]
    D --> E{Euclidean<br/>distance ≤ 0.6?}
    E -->|Yes| F[✅ Match]
    E -->|No| G[❌ No Match]
```

### 🎙️ Voice Recognition

```mermaid
flowchart LR
    A[Classroom Audio] --> B["librosa @ 16kHz"]
    B --> C["librosa.effects.split()<br/>segment speech"]
    C --> D["Resemblyzer VoiceEncoder<br/>256-D Embedding"]
    D --> E{Dot-product<br/>similarity ≥ 0.65?}
    E -->|Yes| F[✅ Identified]
    E -->|No| G[❌ Unidentified]
```

---

## ⚙️ Setup

**1. Clone the repository**

```bash
git clone <repo-url>
cd SnapClass
```

**2. Create a virtual environment**

```bash
python -m venv venv
.\venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure Supabase credentials**

Create `.streamlit/secrets.toml`:

```toml
SUPABASE_URL = "https://your-project.supabase.co"
SUPABASE_KEY = "your-anon-key"
```

**5. Run the app**

```bash
streamlit run app.py
```

---

## ☁️ Deployment

Deployed on **Streamlit Community Cloud**. Configure secrets via the Streamlit dashboard's **Secrets** panel — no `.toml` file needed in production.

---

