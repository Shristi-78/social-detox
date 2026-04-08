---
title: Social Detox RL Environment
emoji: 📱
colorFrom: blue
colorTo: green
sdk: docker
sdk_version: "latest"
app_file: app.py
tags:
  - openenv
pinned: false
---
# 📱 Social Media Detox — OpenEnv RL Environment

> **A real-world reinforcement learning environment** where an AI agent learns to help a student reduce social media addiction — gradually, not cold turkey — while managing FOMO, exam pressure, and the ever-present pushback from social events.

---

## 🧠 Environment Overview

A student is losing **4 hours a day** to Instagram, YouTube, and Twitter without realising it. The environment simulates 60 days of a structured detox plan across three difficulty levels.

**What makes it hard:** the environment *pushes back*. Every time the agent restricts usage, a social event gets announced, a job referral pops up on LinkedIn, or peer pressure spikes. Cold turkey causes a rebound binge — the agent must learn that **gradual reduction outperforms sudden restriction**.

---

## 📊 Observation Space (19 variables)

| Variable | Type | Range | Description |
|---|---|---|---|
| `instagram_time` | float | 0–8h | Daily hours on Instagram |
| `youtube_time` | float | 0–8h | Daily hours on YouTube |
| `twitter_time` | float | 0–8h | Daily hours on Twitter/X |
| `linkedin_time` | float | 0–8h | Daily hours on LinkedIn |
| `addiction_score` | float | 0–1 | Overall addiction level |
| `dopamine_dependency` | float | 0–1 | Dependency on dopamine spikes |
| `self_control` | float | 0–1 | Self-control strength |
| `fomo` | float | 0–1 | Fear of missing out |
| `mood` | float | 0–1 | Emotional wellbeing |
| `productivity` | float | 0–1 | Academic/work productivity |
| `social_connection` | float | 0–1 | Quality of social connections |
| `notifications` | int | 0–30 | Pending notifications |
| `friend_activity` | float | 0–1 | Friends' social media activity |
| `peer_pressure` | float | 0–1 | Peer pressure intensity |
| `upcoming_event` | int | 0/1 | Social event incoming |
| `streak` | int | 0–∞ | Consecutive low-usage days |
| `relapse_risk` | float | 0–1 | Probability of relapse binge |
| `day` | int | 0–60 | Current simulation day |
| `exam_period` | int | 0/1 | Exam period active |

---

## 🎮 Action Space (Discrete, n=10)

| ID | Name | Effect |
|---|---|---|
| 0 | `do_nothing` | No change |
| 1 | `set_time_limit` | Reduce all app usage by 10% |
| 2 | `gradual_reduction` ⭐ | Reduce by 15%, build streak, +self_control |
| 3 | `delete_app` | Instagram −70%, HIGH rebound risk |
| 4 | `allow_event_exception` | +social_connection, −fomo |
| 5 | `offline_activity` | +productivity, +mood |
| 6 | `journal` | −dopamine_dependency, +mood |
| 7 | `notification_filter` | −5 notifications, +self_control |
| 8 | `focus_session` | +productivity, Instagram −20% |
| 9 | `full_detox` | All usage→0, VERY HIGH rebound risk |

---

## 🧩 Tasks (Difficulty Levels)

### 🟢 Easy — `minimize_addiction`
- Low peer pressure, supportive friends, existing offline hobbies
- Goal: drive `addiction_score` below 0.3 by day 60
- Expected score range: **0.55–0.85**

### 🟡 Medium — `balance_life`
- Friend group entirely online, active LinkedIn job search
- Goal: maintain `productivity ≥ 0.6` AND `social_connection ≥ 0.5`
- Expected score range: **0.40–0.70**

### 🔴 Hard — `exam_survival`
- Project coordination on Instagram DMs, anxiety-prone student, phone-addicted roommate
- Cold turkey triggers rebound binge (scaled penalty)
- Goal: `productivity ≥ 0.55` during exams, `relapse_risk ≤ 0.5`
- Expected score range: **0.25–0.55**

---

## 🔄 Environment Dynamics

Three mechanics drive the simulation:

1. **Addiction Loop** — Usage increases `addiction_score`; streaks and `self_control` reduce it
2. **Rebound Effect** — Actions 3 and 9 schedule a usage surge 5 days later
3. **Pushback Scaling** — Hard task amplifies all environmental pressures by 1.5×

---

## 🏆 Reward Function

Dense, per-step reward in `[-1.0, 1.0]`:

```
reward = 0.25 × usage_reward
       + 0.25 × (1 − addiction_score)
       + 0.20 × productivity
       + 0.15 × mood
       + 0.15 × social_connection
       − relapse_penalty  (relapse_risk × 0.3)
       + streak_bonus     (min 0.10)
       − rebound_penalty  (pending rebounds × 0.05)
       − cold_turkey_penalty (0.15 if action ∈ {3, 9})
       + task_specific_shaping
```

---

## 📁 Project Structure

```
social-detox/
├── inference.py      ← AI agent (LLM + fallback policy) [submission entry point]
├── environment.py    ← Core RL environment (reset/step/state/close)
├── dynamics.py       ← Behavioral psychology model
├── models.py         ← Pydantic typed models (Observation, Action, Reward)
├── tasks.py          ← Task configurations (easy/medium/hard)
├── grader.py         ← Task-specific graders (score 0.0–1.0)
├── baseline.py       ← Deterministic rule-based baseline
├── openenv.yaml      ← OpenEnv metadata spec
├── Dockerfile        ← Container definition
├── requirements.txt  ← Python dependencies
└── .env.example      ← Environment variable template
```

---

## 🚀 Setup & Usage

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set environment variables

**macOS / Linux:**
```bash
export HF_TOKEN=your_huggingface_token
export API_BASE_URL=https://api-inference.huggingface.co/v1/   # default
export MODEL_NAME=meta-llama/Llama-3.3-70B-Instruct           # default
```

**Windows (CMD):**
```cmd
set HF_TOKEN=your_huggingface_token
set API_BASE_URL=https://api-inference.huggingface.co/v1/
set MODEL_NAME=meta-llama/Llama-3.3-70B-Instruct
```

### 3. Run the AI agent

```bash
python inference.py
```

Output format:
```
[START] task=easy env=social-detox model=meta-llama/Llama-3.3-70B-Instruct
[STEP] step=1 action='gradual_reduction' reward=0.63 done=false error=null
...
[END] success=true steps=60 rewards=0.63,0.61,...
```

### 4. Run the deterministic baseline

```bash
python baseline.py
```

### 5. Docker

```bash
docker build -t social-detox .
docker run --rm -e HF_TOKEN=your_token social-detox
```

---

## 📈 Baseline Scores (Deterministic Rule-Based Policy, 5 runs, seed=42)

| Task | Score (Mean ± Std) |
|---|---|
| Easy | **0.935 ± 0.002** |
| Medium | **0.677 ± 0.006** |
| Hard | **0.451 ± 0.010** |

> Run `python baseline.py` to reproduce these scores locally.

---

## 💡 Key Design Highlights

- **Novel domain** — social media detox is not an existing OpenEnv problem
- **Rebound mechanic** — cold turkey is explicitly penalised; agent learns gradual > extreme
- **Pushback scaling** — hard tasks amplify environmental resistance dynamically
- **Dense rewards** — every step returns a meaningful signal; no sparse end-of-episode only reward
- **Typed models** — all state/action/reward types use Pydantic for OpenEnv compliance
- **LLM + fallback** — if API is unavailable, rule-based policy kicks in automatically
