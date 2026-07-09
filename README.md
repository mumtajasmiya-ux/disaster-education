# ResqHero Academy - AI-Based Disaster Education System

A complete, production-ready, gamified disaster preparedness education platform tailored for middle school students (Grades 6-8). The project combines interactive gameplay, offline-synthesized alarms and narration, drone radar scanning dashboards, classroom leaderboards, and an AI safety counselor to teach hazard response and mitigation.

---

## 🌟 Key Features

1. **3E Learning Model Structure:**
   - **Phase 1: Exploration:** Immersive articles describing disaster causes, DOs, and DON'Ts, coupled with animated SVG models and Web Speech API narrator engines.
   - **Phase 2: Concept Development:** 3D card flipping decks containing key concepts like fault lines, the Richter scale, and the fire triangle.
   - **Phase 3: Concept Application (Simulation):** A countdown decision-making game with live score indicators, emergency alarms, and post-event reviews.
   - **Phase 4: Assessment (Quiz):** 10-question evaluation exams with grid trackers and automated timers.

2. **AI Safety Counselor (Chatbot):**
   - Clean ChatGPT bubble-layout UI.
   - Contextual NLP keyword routing for Earthquake, Flood, Fire, Cyclone, Tsunami protocols, and Emergency hotlines.
   - Animated typing placeholders and user session chat log storage.

3. **Tactical Drone Command Deck:**
   - Live canvas radar sweep rendering.
   - Mission modes: Wildfire spotting, flood water scans, and seismic damage scans.
   - Click-to-lock coordination tracking and interactive telemetry logs.

4. **Gamification & Student Profiling:**
   - **Leaderboard:** Live ranks of students sorted by experience points (XP).
   - **Achievements:** Visual badge panels unlocking (Tectonic Hero, Storm Tracker, Wave Rider, etc.).
   - **Printable Certificate:** Golden border certificate automatically unlocking once the Preparedness rating reaches 80%.

5. **Premium UI/UX:**
   - Soft glassmorphism overlays and CSS linear gradients.
   - Native dark/light mode toggle.
   - Dynamic alert notifications and ticker feeds.

---

## 🛠️ Technical Architecture

- **Backend:** Python Flask
- **Database:** SQLite (with tables: `Students`, `QuizResults`, `Analytics`, `ChatHistory`)
- **Frontend Design:** Glassmorphic HTML5 / CSS3 / JavaScript (No Tailwind or massive framework dependencies)
- **Charts Engine:** Chart.js
- **Synthesizer Engine:** Web Audio API (programmatic warning siren synthesis)
- **Voice Engine:** Web Speech API

---

## 🚀 Setup & Launch Instructions

### Prerequisites
- Python 3.9 or higher installed on your system.

### Step 1: Install Dependencies
Open your shell (Command Prompt / PowerShell / Terminal) in the project directory and install the requirements:
```bash
pip install -r requirements.txt
```

### Step 2: Launch the Flask Server
Run the Flask application:
```bash
python app.py
```

### Step 3: Open in Browser
Open your browser and navigate to:
```
http://127.0.0.1:5000/
```

---

## 📂 Code Layout

```
Disaster-Education/
│
├── app.py                      # Main entrypoint, routing controllers, and content database
├── database.db                 # SQLite database file (created automatically)
├── requirements.txt            # Project python dependencies
├── README.md                   # Documentation guide
│
├── static/
│   ├── css/
│   │      style.css            # Base stylesheet (variables, fonts, core layouts, themes)
│   │      dashboard.css        # Dashboard grids, badge panels, leaderboard list, toast boxes
│   │      login.css            # Registration layouts, avatar selectors, flash boxes
│   │      quiz.css             # Exam layout, circular navigation numbers, option cards
│   │      chatbot.css          # Bubble shapes, typing dots, suggestions chips
│   │      analytics.css        # Charts grids, widget blocks
│   │
│   └── js/
│          login.js             # Form toggles, avatar highlights, screen loadings
│          dashboard.js         # Theme switching, sidebar drawers, responsive toggles
│          quiz.js              # Exam indices navigation, timer count, answered indicators
│          simulation.js        # Game loop steps, synth siren alarms, score meters
│          chatbot.js           # AJAX messages submit, suggest chips, chat logs clears
│          analytics.js         # Instantiates lines, pie, and bar charts
│          alert.js             # Slides toast advisories, plays security sounds
│
├── templates/
│      login.html               # Authentication landing portal
│      dashboard.html           # Main student hub, leaderboard, achievements
│      exploration.html         # Disaster summary guidelines, text-to-speech reader
│      development.html         # CSS flip cards grid
│      simulation.html          # Interactive alarm decision game
│      quiz.html                # MCQs examination boards
│      result.html              # Grade feedback, canvas confetti, XP awards
│      chatbot.html             # SafetyBot interface
│      analytics.html           # Chart.js visualization canvas items
│      certificate.html         # Print-friendly golden certificate page
│
└── database/
       database.py              # SQLite helper, transactional scripts, schema setup
```
