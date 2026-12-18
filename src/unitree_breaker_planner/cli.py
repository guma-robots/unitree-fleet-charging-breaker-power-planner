"""Command-line interface for Unitree fleet breaker charging load planner."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from .planner import build_demo_payload, plan_fleet_charging


def _format_summary(report: Dict[str, Any]) -> str:
    cs = report["circuit_summary"]
    ws = report["wave_schedule"]
    lines = [
        f"Decision: {report['decision']} | Mode: {cs['recommended_mode']} | Mission: {report['mission_type']} | Zone: {report['environment_zone']}",
        f"Circuit: {cs['voltage_v']:.0f}V / {cs['breaker_amps']:.0f}A (80% Safe Continuous: {cs['safe_continuous_va']:.1f} VA / {cs['safe_continuous_amps']:.2f} A)",
        f"Simultaneous Load: {cs['simultaneous_ac_va']:.1f} VA ({cs['simultaneous_amps']:.2f} A) | Min Breaker for 1-Wave: {ws['minimum_breaker_amps_for_simultaneous']}A",
        f"Cooldown Interval: {report['cooldown_minutes']:.1f} min | Total Turnaround: {ws['total_turnaround_minutes']:.1f} min across {ws['wave_count']} wave(s)",
        f"Pricing Mode: {report['pricing_guard']['pricing_mode']} (no fabricated catalog prices)",
    ]
    for wave in ws["waves"]:
        unit_tags = ", ".join(f"{u['unit_id']}({u['ac_draw_amps']:.2f}A,{u['charge_minutes']:.0f}m)" for u in wave["units"])
        lines.append(
            f"  Wave {wave['wave_index']}: +{wave['start_minute_from_dock']:.1f}..{wave['end_minute_from_dock']:.1f} min | "
            f"{wave['total_ac_va']:.1f} VA ({wave['peak_ac_amps']:.2f} A, {wave['breaker_continuous_utilization_pct']:.1f}% safe limit) -> [{unit_tags}]"
        )
    if report["violations"]:
        lines.append("Violations:")
        for v in report["violations"]:
            lines.append(f"  - [{v['code']}] ({v['unit_id']}) {v['detail']}")
    if report["warnings"]:
        lines.append("Warnings:")
        for w in report["warnings"]:
            lines.append(f"  - [{w['code']}] ({w['unit_id']}) {w['detail']}")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="unitree-breaker-planner",
        description="Unitree multi-robot 110V/230V 16A/32A breaker charging wave planner & 48-pt BMS auditor",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    demo_p = sub.add_parser("demo", help="Run built-in G1 + R1 stage fleet 230V/16A demo")
    demo_p.add_argument("--json", action="store_true", help="Emit JSON output")

    plan_p = sub.add_parser("plan", help="Audit fleet charging JSON and output staggered waves")
    plan_p.add_argument("input_json", type=Path, help="Path to fleet charging request JSON")
    plan_p.add_argument("--json", action="store_true", help="Emit JSON output")

    args = parser.parse_args(argv)
    if args.command == "demo":
        payload = build_demo_payload()
    else:
        payload = json.loads(args.input_json.read_text(encoding="utf-8"))

    report = plan_fleet_charging(payload)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(_format_summary(report))
    return 0 if report["decision"] == "PASS" else 2


if __name__ == "__main__":
    sys.exit(main())
