import random
import copy
from tasks import load_task
from dynamics import apply_action_effects, update_addiction, update_mood
from models import Observation, StepOutput


class SocialMediaDetoxEnv:

    def __init__(self, task: str = "easy"):
        self.task_name = task
        self.config = load_task(task)
        self._state: dict = {}
        self.day: int = 0
        self.done: bool = False
        self._rebound_buffer: list = []
        self.history: list = []

    # ── OpenEnv API ────────────────────────────────────────────────────────

    def reset(self) -> Observation:
        """Reset to initial state and return the first Observation."""
        self.config = load_task(self.task_name)
        self._state = copy.deepcopy(self.config["initial_state"])
        self._state["day"] = 0
        self.day = 0
        self.done = False
        self._rebound_buffer = []
        self.history = []
        return Observation(**self._state)

    def step(self, action: int) -> tuple:
        """
        Apply action, advance one day.
        Returns: (Observation, reward: float, done: bool, info: dict)
        """
        if self.done:
            raise RuntimeError("Episode is done. Call reset() first.")

        action = max(0, min(9, int(action)))  # clamp to valid range

        # 1. Apply action effects
        self._state = apply_action_effects(self._state, action, self.config)

        # 2. Schedule rebound for cold-turkey actions (3 = delete_app, 9 = full_detox)
        if action in (3, 9):
            penalty = 0.3 * self._state["addiction_score"]
            self._rebound_buffer.append({
                "trigger_day": self.day + 5,
                "penalty": penalty,
            })

        # 3. Trigger pending rebounds
        for event in list(self._rebound_buffer):
            if event["trigger_day"] <= self.day:
                surge = event["penalty"] * self.config.get("pushback_scaling", 1.0)
                self._state["instagram_time"] += surge
                self._state["relapse_risk"] = min(1.0, self._state["relapse_risk"] + 0.12)
                self._rebound_buffer.remove(event)

        # 4. Update behavioral dynamics
        self._state = update_addiction(self._state)
        self._state = update_mood(self._state)

        # 5. Inject stochastic environmental events
        self._inject_random_events()

        # 6. Clamp all state variables to valid ranges
        self._clamp_state()

        # 7. Advance day
        self.day += 1
        self._state["day"] = self.day

        # 8. Compute reward
        reward = self._calculate_reward(action)

        # 9. Check termination
        self.done = self.day >= self.config["max_days"]

        # 10. Record history
        self.history.append(self._state.copy())

        return Observation(**self._state), reward, self.done, {}

    def state(self) -> Observation:
        """Return current state as a typed Observation."""
        return Observation(**self._state)

    def close(self):
        """No-op; required by OpenEnv spec."""
        pass

    # ── Typed step helper ──────────────────────────────────────────────────

    def step_api(self, action: int) -> StepOutput:
        obs, reward, done, info = self.step(action)
        return StepOutput(observation=obs, reward=reward, done=done, info=info)

    # ── Reward ─────────────────────────────────────────────────────────────

    def _calculate_reward(self, action: int) -> float:
        s = self._state

        total_usage = (
            s["instagram_time"] + s["youtube_time"]
            + s["twitter_time"] + s["linkedin_time"]
        )

        usage_reward        = max(0.0, (6.0 - total_usage) / 6.0)
        addiction_reward    = 1.0 - s["addiction_score"]
        productivity_reward = s["productivity"]
        mood_reward         = s["mood"]
        social_reward       = s["social_connection"]

        relapse_penalty = s["relapse_risk"] * 0.3
        streak_bonus    = min(0.10, s["streak"] * 0.005)
        rebound_penalty = len(self._rebound_buffer) * 0.05

        # Penalise cold-turkey actions directly (rebound mechanic)
        cold_turkey_penalty = 0.15 if action in (3, 9) else 0.0

        reward = (
            0.25 * usage_reward
            + 0.25 * addiction_reward
            + 0.20 * productivity_reward
            + 0.15 * mood_reward
            + 0.15 * social_reward
            - relapse_penalty
            + streak_bonus
            - rebound_penalty
            - cold_turkey_penalty
        )

        # Task-specific shaping
        goal = self.config.get("goal", "")
        if goal == "exam_survival":
            reward += 0.20 * s["productivity"]
        elif goal == "balance_life":
            reward += 0.10 * s["productivity"]
            reward += 0.10 * s["social_connection"]
        elif goal == "minimize_addiction":
            reward += 0.20 * (1.0 - s["addiction_score"])

        return round(max(-1.0, min(1.0, reward)), 4)

    # ── Environment dynamics ───────────────────────────────────────────────

    def _inject_random_events(self):
        scaling = self.config.get("pushback_scaling", 1.0)

        # Peer pressure drift
        self._state["peer_pressure"] = min(1.0, max(0.0,
            self._state.get("peer_pressure", 0.5)
            + random.uniform(-0.08, 0.12) * scaling
        ))

        # Social event spike (environment pushes back!)
        if random.random() < self.config["event_prob"]:
            self._state["fomo"] = min(1.0, self._state["fomo"] + 0.15 * scaling)
            self._state["notifications"] = min(30, self._state["notifications"] + int(5 * scaling))
            self._state["upcoming_event"] = 1
        else:
            self._state["upcoming_event"] = 0

        # Exam pressure
        if random.random() < self.config["exam_prob"]:
            self._state["exam_period"] = 1
            self._state["productivity"] = max(0.0, self._state["productivity"] - 0.10)
            self._state["instagram_time"] += 0.25 * scaling
        else:
            self._state["exam_period"] = 0

        # Peer pressure amplifies notifications
        if self._state["friend_activity"] > 0.7:
            peer = self._state["peer_pressure"]
            self._state["notifications"] = min(
                30,
                self._state["notifications"] + int(peer * 4 * scaling)
            )

    def _clamp_state(self):
        for key in ["instagram_time", "youtube_time", "twitter_time", "linkedin_time"]:
            self._state[key] = max(0.0, min(8.0, self._state[key]))

        for key in [
            "addiction_score", "dopamine_dependency", "self_control",
            "fomo", "mood", "productivity", "social_connection",
            "friend_activity", "relapse_risk", "peer_pressure",
        ]:
            self._state[key] = max(0.0, min(1.0, self._state[key]))

        self._state["notifications"] = max(0, min(30, self._state["notifications"]))
        self._state["streak"] = max(0, self._state["streak"])
