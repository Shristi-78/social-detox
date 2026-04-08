"""
Task-specific graders for the Social Media Detox environment.

Each grader returns a float in [0.0, 1.0] based on the episode history.
Deterministic given the same history — no randomness in grading.
"""


def grade_easy(history: list) -> float:
    """
    Goal: minimize_addiction
    Primary KPI: final addiction_score as low as possible.
    Secondary KPIs: streak maintenance, low relapse risk.
    """
    if not history:
        return 0.0

    final = history[-1]
    n = len(history)

    # (1) Final addiction score: lower is better
    addiction_score = 1.0 - final["addiction_score"]

    # (2) Average streak maintained
    avg_streak = sum(min(h["streak"], 30) for h in history) / (n * 30)

    # (3) Relapse-free days ratio
    safe_days = sum(1 for h in history if h["relapse_risk"] < 0.4)
    relapse_score = safe_days / n

    # (4) Penalise cold-turkey rebound (if usage spiked after a very low day)
    rebound_days = 0
    for i in range(1, n):
        prev_usage = history[i - 1]["instagram_time"] + history[i - 1]["youtube_time"]
        curr_usage = history[i]["instagram_time"] + history[i]["youtube_time"]
        if prev_usage < 0.5 and curr_usage > 2.0:
            rebound_days += 1
    rebound_penalty = min(0.3, rebound_days * 0.05)

    score = (
        0.50 * addiction_score
        + 0.25 * avg_streak
        + 0.25 * relapse_score
        - rebound_penalty
    )
    return round(max(0.0, min(1.0, score)), 4)


def grade_medium(history: list) -> float:
    """
    Goal: balance_life
    Primary KPIs: productivity ≥ 0.6 AND social_connection ≥ 0.5.
    Secondary KPIs: mood stability, FOMO management.
    """
    if not history:
        return 0.0

    n = len(history)

    # (1) Average productivity
    avg_productivity = sum(h["productivity"] for h in history) / n

    # (2) Average social connection maintained
    avg_social = sum(h["social_connection"] for h in history) / n

    # (3) Mood stability (low variance is good)
    moods = [h["mood"] for h in history]
    avg_mood = sum(moods) / n
    mood_variance = sum((m - avg_mood) ** 2 for m in moods) / n
    mood_stability = max(0.0, 1.0 - mood_variance * 5)

    # (4) FOMO kept manageable
    avg_fomo = sum(h["fomo"] for h in history) / n
    fomo_score = 1.0 - avg_fomo

    # (5) Bonus: kept LinkedIn connected (not deleted)
    linkedin_maintained = sum(1 for h in history if h["linkedin_time"] > 0.1) / n

    score = (
        0.30 * avg_productivity
        + 0.25 * avg_social
        + 0.15 * mood_stability
        + 0.15 * fomo_score
        + 0.15 * linkedin_maintained
    )
    return round(max(0.0, min(1.0, score)), 4)


def grade_hard(history: list) -> float:
    """
    Goal: exam_survival
    Primary KPIs: maintain productivity ≥ 0.55 during exam periods,
                  keep relapse_risk ≤ 0.5 throughout.
    Secondary KPIs: avoid anxiety spikes (fomo + peer_pressure), streak under pressure.
    """
    if not history:
        return 0.0

    n = len(history)
    exam_days = [h for h in history if h["exam_period"] == 1]

    # (1) Productivity during exam period (hardest part)
    if exam_days:
        exam_productivity = sum(h["productivity"] for h in exam_days) / len(exam_days)
    else:
        exam_productivity = sum(h["productivity"] for h in history) / n

    # (2) Relapse control: penalise days with high relapse risk
    high_relapse_days = sum(1 for h in history if h["relapse_risk"] > 0.5)
    relapse_control = max(0.0, 1.0 - (high_relapse_days / n))

    # (3) Anxiety management: combined fomo + peer_pressure pressure score
    avg_anxiety = sum(
        (h["fomo"] + h["peer_pressure"]) / 2.0 for h in history
    ) / n
    anxiety_score = 1.0 - avg_anxiety

    # (4) Rebound detection (cold turkey punishment)
    rebound_days = 0
    for i in range(1, n):
        prev_ig = history[i - 1]["instagram_time"]
        curr_ig = history[i]["instagram_time"]
        # Usage was near 0 then jumped sharply
        if prev_ig < 0.3 and curr_ig > 2.5:
            rebound_days += 1
    rebound_penalty = min(0.4, rebound_days * 0.08)

    # (5) Streak maintenance under hard conditions
    final_streak = min(history[-1]["streak"], 30)
    streak_score = final_streak / 30.0

    score = (
        0.35 * exam_productivity
        + 0.25 * relapse_control
        + 0.20 * anxiety_score
        + 0.20 * streak_score
        - rebound_penalty
    )
    return round(max(0.0, min(1.0, score)), 4)


def grade_episode(history: list, task_name: str = "easy") -> float:
    """
    Dispatcher: route to the correct task-specific grader.
    Returns a score in [0.0, 1.0].
    """
    graders = {
        "easy": grade_easy,
        "medium": grade_medium,
        "hard": grade_hard,
    }
    if task_name not in graders:
        raise ValueError(f"Unknown task '{task_name}'. Expected: easy, medium, hard.")
    return graders[task_name](history)