"""
inference.py — Social Media Detox OpenEnv
==========================================
Hackathon submission script.
Output format (stdout):
  [START] task=<name> env=social-detox model=<model>
  [STEP]  step=<n> action=<a> reward=<r:.2f> done=<true|false> error=<msg|null>
  [END]   success=<true|false> steps=<n> rewards=<r1,r2,...>
"""

import os
import sys
from openai import OpenAI
from environment import SocialMediaDetoxEnv

# ── Environment variables ───────────────────────────────────────────────────
API_BASE_URL = os.getenv("API_BASE_URL", "https://router.huggingface.co/v1/")
MODEL_NAME   = os.getenv("MODEL_NAME",   "Qwen/Qwen2.5-7B-Instruct")
HF_TOKEN     = os.getenv("HF_TOKEN")

if not HF_TOKEN:
    raise ValueError("HF_TOKEN environment variable is required.")

# ── OpenAI client ────────────────────────────────────────────────────────────
client = OpenAI(base_url=API_BASE_URL, api_key=HF_TOKEN)

# ── Action descriptions (shown in LLM prompt) ────────────────────────────────
ACTION_DESCRIPTIONS = {
    0: "do_nothing",
    1: "set_time_limit (reduce all app usage by 10%)",
    2: "gradual_reduction (reduce by 15%, +streak, +self_control) ← RECOMMENDED",
    3: "delete_app (instagram -70%, high rebound risk!)",
    4: "allow_event_exception (+social_connection, -fomo)",
    5: "offline_activity (+productivity, +mood)",
    6: "journal (-dopamine_dependency, +mood)",
    7: "notification_filter (-5 notifications, +self_control)",
    8: "focus_session (+productivity, reduce instagram by 20%)",
    9: "full_detox (all usage→0, VERY HIGH rebound risk!)",
}


def _action_list_str() -> str:
    return "\n".join(f"  {k}: {v}" for k, v in ACTION_DESCRIPTIONS.items())


def choose_action(state: dict, task: str) -> tuple[int, str | None]:
    """Use LLM to pick an action. Returns (action_int, error_or_None)."""
    prompt = (
        f"You are managing a student's social media detox. Task difficulty: {task}.\n\n"
        f"Current state:\n"
        + "\n".join(f"  {k}: {v}" for k, v in state.items())
        + f"\n\nAvailable actions:\n{_action_list_str()}\n\n"
        "Rules:\n"
        "- Prefer gradual_reduction (2) over cold turkey approaches (9, 3).\n"
        "- If relapse_risk > 0.5, avoid actions 3 and 9.\n"
        "- If upcoming_event=1, consider allow_event_exception (4).\n"
        "- If exam_period=1, favour focus_session (8) or offline_activity (5).\n\n"
        "Reply with ONLY a single digit (0–9). No explanation."
    )

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=5,
            temperature=0.0,
        )
        text = response.choices[0].message.content.strip()
        for ch in text:
            if ch.isdigit():
                return max(0, min(9, int(ch))), None
        return _fallback_action(state), f"unparseable_response:{text[:30]}"
    except Exception as exc:
        return _fallback_action(state), f"api_error:{str(exc)[:60]}"


def _fallback_action(state: dict) -> int:
    """Rule-based fallback when LLM is unavailable."""
    if state.get("relapse_risk", 0) > 0.5:
        return 5   # offline activity — safe
    if state.get("addiction_score", 0) > 0.7:
        return 2   # gradual reduction
    if state.get("notifications", 0) > 18:
        return 7   # filter notifications
    if state.get("exam_period", 0) == 1:
        return 8   # focus session
    if state.get("upcoming_event", 0) == 1 and state.get("fomo", 0) > 0.6:
        return 4   # allow event exception
    if state.get("productivity", 1) < 0.5:
        return 8   # focus session
    return 2       # default: gradual reduction


def run_task(task: str):
    """Run one episode and emit the required log lines."""
    env = SocialMediaDetoxEnv(task)
    state = env.reset()

    print(f"[START] task={task} env=social-detox model={MODEL_NAME}")

    rewards: list[float] = []
    step_n = 0
    success = False
    last_error = None

    try:
        done = False
        while not done:
            step_n += 1
            # Convert Observation → dict for choose_action and fallback logic
            state_dict = state.model_dump() if hasattr(state, "model_dump") else state
            action, error = choose_action(state_dict, task)
            last_error = error

            state, reward, done, _info = env.step(action)
            rewards.append(reward)

            print(
    f"[STEP] step={step_n} action={action} "
    f"reward={reward:.2f} done={'true' if done else 'false'} "
    f"error={'null' if error is None else error}"
)

        success = True
    except Exception as exc:
        last_error = str(exc)
    finally:
        env.close()
        rewards_str = ",".join(f"{r:.2f}" for r in rewards)
        print(
            f"[END] success={'true' if success else 'false'} "
            f"steps={step_n} "
            f"rewards={rewards_str if rewards_str else '0.00'}"
        )


if __name__ == "__main__":
    tasks = ["easy", "medium", "hard"]
    for t in tasks:
        run_task(t)