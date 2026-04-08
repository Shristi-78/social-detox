def load_task(task_name: str) -> dict:
    """Return task configuration for the given difficulty level."""

    base_state = {
        "instagram_time": 2.0,
        "youtube_time": 1.5,
        "twitter_time": 0.5,
        "linkedin_time": 0.5,
        "addiction_score": 0.6,
        "dopamine_dependency": 0.7,
        "self_control": 0.5,
        "fomo": 0.5,
        "mood": 0.5,
        "productivity": 0.4,
        "social_connection": 0.6,
        "notifications": 10,
        "friend_activity": 0.5,
        "peer_pressure": 0.5,
        "upcoming_event": 0,
        "streak": 0,
        "relapse_risk": 0.2,
        "day": 0,
        "exam_period": 0,
    }

    if task_name == "easy":
        # Supportive environment: offline hobbies exist, low social pressure
        state = base_state.copy()
        state.update({
            "addiction_score": 0.5,
            "self_control": 0.65,
            "peer_pressure": 0.3,
            "friend_activity": 0.4,
            "relapse_risk": 0.1,
            "fomo": 0.3,
        })
        return {
            "initial_state": state,
            "event_prob": 0.08,
            "exam_prob": 0.03,
            "max_days": 60,
            "goal": "minimize_addiction",
            "pushback_scaling": 0.5,
            "description": (
                "Low social pressure, supportive friends, existing offline hobbies. "
                "Goal: reduce addiction score below 0.3 by day 60."
            ),
        }

    elif task_name == "medium":
        # Online-only friend group + active job search on LinkedIn
        state = base_state.copy()
        state.update({
            "addiction_score": 0.65,
            "self_control": 0.45,
            "peer_pressure": 0.6,
            "friend_activity": 0.8,
            "notifications": 15,
            "linkedin_time": 1.0,
            "fomo": 0.6,
        })
        return {
            "initial_state": state,
            "event_prob": 0.2,
            "exam_prob": 0.1,
            "max_days": 60,
            "goal": "balance_life",
            "pushback_scaling": 1.0,
            "description": (
                "Friend group is entirely online, active LinkedIn job hunt, "
                "one platform has irreplaceable content. "
                "Goal: maintain productivity ≥ 0.6 AND social_connection ≥ 0.5."
            ),
        }

    elif task_name == "hard":
        # Project coordination via Instagram DMs + anxious student + phone-addicted roommate
        state = base_state.copy()
        state.update({
            "addiction_score": 0.78,
            "dopamine_dependency": 0.85,
            "self_control": 0.3,
            "peer_pressure": 0.85,
            "friend_activity": 0.9,
            "notifications": 22,
            "relapse_risk": 0.45,
            "fomo": 0.75,
            "mood": 0.35,
            "instagram_time": 3.0,
            "youtube_time": 2.0,
        })
        return {
            "initial_state": state,
            "event_prob": 0.32,
            "exam_prob": 0.22,
            "max_days": 60,
            "goal": "exam_survival",
            "pushback_scaling": 1.5,
            "description": (
                "Semester project coordination on Instagram DMs, detox triggers anxiety, "
                "roommate constantly on phone. Cold turkey causes rebound binge. "
                "Goal: survive exam period with productivity ≥ 0.55 and relapse_risk ≤ 0.5."
            ),
        }

    else:
        raise ValueError(
            f"Unknown task '{task_name}'. Valid options: 'easy', 'medium', 'hard'."
        )
