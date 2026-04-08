"""
baseline.py — Deterministic rule-based agent baseline
======================================================
Runs 5 episodes per task and reports reproducible scores using task-specific graders.
No LLM required.
"""

import random
from environment import SocialMediaDetoxEnv
from grader import grade_episode


def policy(state: dict, task: str) -> int:
    """
    Rule-based policy. Encodes known-good heuristics for each difficulty.
    Returns action in [0, 9].
    """
    addiction  = state.get("addiction_score", 0)
    relapse    = state.get("relapse_risk", 0)
    notifs     = state.get("notifications", 0)
    prod       = state.get("productivity", 1)
    fomo       = state.get("fomo", 0)
    exam       = state.get("exam_period", 0)
    event      = state.get("upcoming_event", 0)

    # Never go cold turkey if rebound risk is high
    if relapse > 0.5:
        return 5   # offline activity — safe recovery

    if exam == 1:
        return 8   # focus session during exams

    if event == 1 and fomo > 0.6:
        return 4   # allow the event (social connection matters)

    if addiction > 0.75:
        return 2   # gradual reduction

    if notifs > 18:
        return 7   # notification filter

    if prod < 0.45:
        return 8   # focus session

    if task == "easy":
        return 2   # keep reducing gradually
    elif task == "medium":
        # Balance: alternate between productivity boost and social maintenance
        return 5 if addiction < 0.5 else 2
    else:
        # Hard: journal to reduce dopamine dependency
        return 6 if state.get("dopamine_dependency", 0) > 0.7 else 2


def run_episode(task: str) -> list:
    """Run one full episode, return history of state dicts."""
    env = SocialMediaDetoxEnv(task)
    obs = env.reset()
    done = False
    history = []

    while not done:
        state_dict = obs.model_dump()
        action = policy(state_dict, task)
        obs, reward, done, _ = env.step(action)
        history.append(obs.model_dump())

    env.close()
    return history


if __name__ == "__main__":
    tasks = ["easy", "medium", "hard"]
    print("\n" + "=" * 50)
    print("  Social Media Detox — Baseline Scores")
    print("=" * 50)

    for t in tasks:
        random.seed(42)   # reproducible
        scores = []
        for run in range(5):
            history = run_episode(t)
            score = grade_episode(history, t)
            scores.append(score)

        mean  = sum(scores) / len(scores)
        stdev = (sum((s - mean) ** 2 for s in scores) / len(scores)) ** 0.5
        runs  = "  ".join(f"{s:.3f}" for s in scores)
        print(f"\n  Task : {t.upper()}")
        print(f"  Runs : {runs}")
        print(f"  Mean : {mean:.3f}  ±{stdev:.3f}")

    print("\n" + "=" * 50 + "\n")