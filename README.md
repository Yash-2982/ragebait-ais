# 🤖⚔️ Ragebait AIs
### Multi-Agent AI Debate Arena

Ragebait AIs is a multi-agent AI debate system where two AI debaters argue opposing sides of a topic while a third AI judge evaluates the arguments using structured scoring and logical analysis.

The system simulates a full debate with **Opening Arguments → Rebuttals → Closing Statements**, then a Judge AI returns a structured verdict including logical scores, reasoning, and detected fallacies.

> Built to demonstrate multi-agent AI orchestration, prompt engineering, structured evaluation, and full-stack AI system design.

---

## 🎬 Demo Concept

**Example topic:** *Should companies adopt a 4-day workweek?*

```
A1 Opening      →   B1 Opening
A2 Rebuttal     →   B2 Rebuttal
A3 Closing      →   B3 Closing
                ↓
         🧑‍⚖️ Judge Verdict
  Winner · Scores · Fallacies · Best Line
```

---

## ✨ Key Features

### 🥊 Multi-Agent Debate Engine
Two independent LLM agents argue opposite positions. Each agent receives the opponent's previous argument before responding.

| Agent | Role |
|---|---|
| Debater A | PRO |
| Debater B | CON |

### 🧑‍⚖️ AI Judge Evaluation
A third AI agent evaluates the full debate using structured metrics:

| Metric | Description |
|---|---|
| Logic | Strength of reasoning |
| Evidence | Supporting facts / examples |
| Persuasion | Convincing power |
| Clarity | Structure and readability |
| Tone Control | Adherence to debate rules |

### 🧠 Logical Fallacy Detection
The judge analyzes arguments and flags reasoning mistakes including:
- Ad hominem
- Strawman
- False dilemma
- Slippery slope
- Anecdotal evidence
- Appeal to emotion
- Hasty generalization
- False cause

### 🖥️ Interactive Debate Arena UI
- Debaters appear side-by-side
- Arguments appear sequentially
- Judge verdict appears between rounds
- Scoreboard updates dynamically

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    User --> Frontend
    Frontend --> BackendAPI

    BackendAPI --> DebateEngine

    DebateEngine --> DebaterA
    DebateEngine --> DebaterB
    DebateEngine --> JudgeAI

    DebaterA --> LLM
    DebaterB --> LLM
    JudgeAI --> LLM

    LLM --> BackendAPI
    BackendAPI --> Frontend
```

### Debate Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant DebaterA
    participant DebaterB
    participant Judge

    User->>Frontend: Enter topic
    Frontend->>Backend: Create debate

    Backend->>DebaterA: Generate opening
    DebaterA->>Backend: A1

    Backend->>DebaterB: Generate response
    DebaterB->>Backend: B1

    Backend->>Judge: Evaluate round
    Judge->>Backend: Scores + fallacies

    Backend->>Frontend: Update debate UI
```

---

## 📁 Project Structure

```
AI Ragebait/
└── debatefarm/
    ├── backend/
    │   ├── app/
    │   │   ├── guards.py       # Safety and tone guardrails
    │   │   ├── llm.py          # LLM API interaction
    │   │   ├── main.py         # FastAPI server and routes
    │   │   ├── models.py       # Debate configuration models
    │   │   ├── prompts.py      # LLM prompt templates
    │   │   └── store.py        # Debate state management
    │   ├── venv/
    │   ├── .env
    │   └── requirements.txt
    │
    └── frontend/
        ├── src/
        │   ├── components/
        │   │   ├── Arena.jsx         # Debate visualization
        │   │   ├── Controls.jsx      # Topic & config input
        │   │   ├── JudgeVerdict.jsx  # Judge evaluation card
        │   │   └── Scoreboard.jsx    # Debate scores display
        │   ├── api.js
        │   ├── App.jsx
        │   ├── main.jsx
        │   └── styles.css
        ├── index.html
        ├── package.json
        ├── vite.config.js
        └── .env
```

---

## ⚙️ Running Locally

### Backend

```bash
# Install dependencies
pip install -r backend/requirements.txt

# Create .env
echo "OPENROUTER_API_KEY=your_api_key_here" > backend/.env

# Start server
python backend/app/main.py
```

Server runs at: `http://localhost:8000`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: `http://localhost:5173`

---

## 📊 Example Judge Output

```json
{
  "winner": "debater_b",
  "scores": {
    "debater_a": {
      "logic": 7.2,
      "evidence": 6.5,
      "persuasion": 7.0,
      "clarity": 8.0,
      "tone_control": 9.0
    },
    "debater_b": {
      "logic": 8.1,
      "evidence": 7.5,
      "persuasion": 8.3,
      "clarity": 8.2,
      "tone_control": 9.2
    }
  },
  "key_reasons": [
    "B5 effectively counters A4's productivity claim",
    "A7 relies heavily on anecdotal evidence"
  ],
  "fallacies_detected": {
    "debater_a": ["anecdotal_evidence"],
    "debater_b": []
  },
  "best_line": {
    "speaker": "debater_b",
    "text": "If productivity needs pajamas to succeed, maybe the office was never the problem."
  }
}
```

---

## 💡 Why This Project Is Interesting

| Concept | What It Demonstrates |
|---|---|
| 🤖 Multi-Agent Systems | Multiple LLM agents interacting in a controlled environment |
| 🛠️ Prompt Engineering | Separate, structured prompts for debater and judge roles |
| 🧠 AI Reasoning Eval | Logical quality scoring and fallacy detection |
| 🌐 Full-Stack AI App | Backend AI orchestration + interactive frontend visualization |

---

## 👨‍💻 Author

**Yash Rahul Chitte**  
MS Computer Science — Stevens Institute of Technology
