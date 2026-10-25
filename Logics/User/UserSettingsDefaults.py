from datetime import time, timedelta


class UserSettingsDefaults:
    """Initial values of the settings a new user gets. After onboarding the values live in the database."""

    evening_summary_time = time(22, 0)
    # Minutes relative to the start of a task.
    reminder_steps = (-10, 0, 5, 15)
    late_threshold = timedelta(hours=2)
    ignore_penalty = 5
    purchases_per_day = 2
    timer_milestones = True
    # System value, the user does not change it.
    onboarding_bonus = 20
