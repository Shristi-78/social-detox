import random
import numpy as np

def apply_action_effects(state, action, config):
    # Actions
    if action == 0:  # do nothing
        pass

    elif action == 1:  # set time limit
        state["instagram_time"] *= 0.9
        state["youtube_time"] *= 0.9

    elif action == 2:  # gradual reduction
        state["instagram_time"] *= 0.85
        state["youtube_time"] *= 0.85
        state["streak"] += 1
        state["self_control"] += 0.02

    elif action == 3:  # delete app
        state["instagram_time"] *= 0.3
        state["relapse_risk"] += 0.15

    elif action == 4:  # allow event exception
        state["social_connection"] += 0.1
        state["fomo"] -= 0.05

    elif action == 5:  # offline activity
        state["productivity"] += 0.08
        state["mood"] += 0.05

    elif action == 6:  # journal
        state["dopamine_dependency"] -= 0.05
        state["mood"] += 0.05

    elif action == 7:  # notification filter
        state["notifications"] -= 5
        state["self_control"] += 0.02

    elif action == 8:  # focus session
        state["productivity"] += 0.12
        state["instagram_time"] *= 0.8

    elif action == 9:  # full detox
        state["instagram_time"] = 0
        state["youtube_time"] = 0
        state["relapse_risk"] += 0.25

    return state


def update_addiction(state):
    total_usage = (
        state["instagram_time"]
        + state["youtube_time"]
        + state["twitter_time"]
        + state["linkedin_time"]
    )

    # Addiction increases with usage
    state["addiction_score"] += 0.04 * total_usage

    # Addiction decreases with streak
    state["addiction_score"] -= 0.03 * state["streak"]

    # Rebound effect
    if state["relapse_risk"] > 0.5:
        rebound = random.random() * 0.2
        state["instagram_time"] += rebound

    return state


def update_mood(state):
    state["mood"] = (
        0.4 * (1 - state["addiction_score"])
        + 0.3 * state["productivity"]
        + 0.3 * state["social_connection"]
    )
    return state