"""Zero-dependency Unitree fleet charging breaker load planner & 48-pt BMS auditor."""

from .planner import (
    DEFAULT_ROBOT_PROFILES,
    SUPPORTED_BREAKER_PRESETS,
    build_demo_payload,
    plan_fleet_charging,
)

__all__ = [
    "DEFAULT_ROBOT_PROFILES",
    "SUPPORTED_BREAKER_PRESETS",
    "build_demo_payload",
    "plan_fleet_charging",
]
__version__ = "1.0.0"
