"""Unit tests for unitree_breaker_planner."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from unitree_breaker_planner import build_demo_payload, plan_fleet_charging
from unitree_breaker_planner.cli import main as cli_main

REPO_ROOT = Path(__file__).resolve().parents[1]


class BreakerPlannerTests(unittest.TestCase):
    def test_demo_230v16a_staggered_waves_pass(self) -> None:
        report = plan_fleet_charging(build_demo_payload())
        self.assertEqual(report["decision"], "PASS")
        self.assertEqual(report["circuit_summary"]["recommended_mode"], "STAGGERED_WAVES")
        self.assertGreaterEqual(report["wave_schedule"]["wave_count"], 2)
        for wave in report["wave_schedule"]["waves"]:
            self.assertLessEqual(wave["total_ac_va"], report["circuit_summary"]["safe_continuous_va"])

    def test_pricing_mode_defaults_to_custom_quote_only_null(self) -> None:
        report = plan_fleet_charging(build_demo_payload())
        self.assertEqual(report["pricing_guard"]["pricing_mode"], "custom_quote_only")
        self.assertIsNone(report["pricing_guard"]["fleet_rental_rate_usd"])
        self.assertIsNone(report["pricing_guard"]["jifubao_48pt_unit_price_usd"])

    def test_230v32a_simultaneous_g1_fleet(self) -> None:
        payload = build_demo_payload()
        payload["circuit"] = {"preset": "230v_32a"}
        report = plan_fleet_charging(payload)
        self.assertEqual(report["decision"], "PASS")
        self.assertEqual(report["circuit_summary"]["recommended_mode"], "SIMULTANEOUS")
        self.assertEqual(report["wave_schedule"]["wave_count"], 1)

    def test_single_b2_charger_exceeds_110v16a_continuous_limit(self) -> None:
        payload = {
            "mission_type": "substation_patrol",
            "environment_zone": "outdoor_industrial",
            "cooldown_minutes": 12,
            "circuit": {"preset": "110v_16a"},
            "fleet": [
                {
                    "unit_id": "b2-01",
                    "model": "b2",
                    "ownership": "new",
                    "soc_start_pct": 25,
                    "battery_temp_c": 34.0,
                }
            ],
        }
        report = plan_fleet_charging(payload)
        self.assertEqual(report["decision"], "REJECT")
        codes = {v["code"] for v in report["violations"]}
        self.assertIn("SINGLE_CHARGER_EXCEEDS_BREAKER_LIMIT", codes)
        self.assertEqual(report["wave_schedule"]["wave_count"], 0)

    def test_short_cooldown_below_10_min_rejected(self) -> None:
        payload = build_demo_payload()
        payload["cooldown_minutes"] = 5
        report = plan_fleet_charging(payload)
        self.assertEqual(report["decision"], "REJECT")
        codes = {v["code"] for v in report["violations"]}
        self.assertIn("THERMAL_COOLDOWN_TOO_SHORT", codes)

    def test_battery_over_temp_rejected(self) -> None:
        payload = build_demo_payload()
        payload["fleet"][0]["battery_temp_c"] = 48.0
        report = plan_fleet_charging(payload)
        self.assertEqual(report["decision"], "REJECT")
        codes = {v["code"] for v in report["violations"]}
        self.assertIn("BATTERY_OVER_TEMP_BEFORE_CHARGE", codes)

    def test_preowned_missing_48pt_bms_rejected(self) -> None:
        payload = build_demo_payload()
        payload["fleet"][1]["ownership"] = "preowned"
        payload["fleet"][1]["bms_48pt_check"]["bms_48pt_inspected"] = False
        report = plan_fleet_charging(payload)
        self.assertEqual(report["decision"], "REJECT")
        codes = {v["code"] for v in report["violations"]}
        self.assertIn("UNVERIFIED_PREOWNED_CHARGER_BMS", codes)

    def test_bms_high_cell_imbalance_and_low_soh_rejected(self) -> None:
        payload = build_demo_payload()
        payload["fleet"][0]["bms_48pt_check"] = {
            "bms_48pt_inspected": True,
            "cell_imbalance_mv": 62.0,
            "soh_pct": 75.0,
        }
        report = plan_fleet_charging(payload)
        self.assertEqual(report["decision"], "REJECT")
        codes = {v["code"] for v in report["violations"]}
        self.assertIn("BMS_CELL_IMBALANCE_HIGH", codes)
        self.assertIn("BATTERY_SOH_BELOW_THRESHOLD", codes)

    def test_charger_terminal_arc_fan_and_sn_faults_rejected(self) -> None:
        payload = build_demo_payload()
        payload["fleet"][0]["bms_48pt_check"] = {
            "bms_48pt_inspected": True,
            "charger_pin_burn_or_arc": True,
            "fan_airflow_ok": False,
            "adapter_sn_matched": False,
        }
        report = plan_fleet_charging(payload)
        self.assertEqual(report["decision"], "REJECT")
        codes = {v["code"] for v in report["violations"]}
        self.assertIn("CHARGER_TERMINAL_DAMAGE", codes)
        self.assertIn("CHARGER_COOLING_FAULT", codes)
        self.assertIn("CHARGER_SN_MISMATCH", codes)

    def test_h2_blocked_for_stage_choreography(self) -> None:
        payload = build_demo_payload()
        payload["fleet"] = [
            {
                "unit_id": "h2-01",
                "model": "h2",
                "ownership": "new",
                "soc_start_pct": 30,
                "battery_temp_c": 32.0,
            }
        ]
        report = plan_fleet_charging(payload)
        self.assertEqual(report["decision"], "REJECT")
        codes = {v["code"] for v in report["violations"]}
        self.assertIn("H2_NO_STAGE_DANCE", codes)

    def test_non_ex_ip67_b2_blocked_in_zone_1_while_b2_ex_passes(self) -> None:
        bad_payload = {
            "mission_type": "hazmat_patrol",
            "environment_zone": "zone_1",
            "cooldown_minutes": 12,
            "circuit": {"preset": "230v_16a"},
            "fleet": [{"unit_id": "b2-std", "model": "b2", "ownership": "new", "soc_start_pct": 20}],
        }
        bad_report = plan_fleet_charging(bad_payload)
        self.assertEqual(bad_report["decision"], "REJECT")
        self.assertIn("NON_EX_IP67_IN_HAZARDOUS_ZONE", {v["code"] for v in bad_report["violations"]})

        good_payload = {
            "mission_type": "hazmat_patrol",
            "environment_zone": "zone_1",
            "cooldown_minutes": 12,
            "circuit": {"preset": "230v_16a"},
            "fleet": [{"unit_id": "b2-ex-01", "model": "b2_ex", "ownership": "new", "soc_start_pct": 20}],
        }
        good_report = plan_fleet_charging(good_payload)
        self.assertEqual(good_report["decision"], "PASS")

    def test_cli_examples_exit_codes(self) -> None:
        pass_path = REPO_ROOT / "examples" / "g1_r1_show_230v16a_pass.json"
        reject_path = REPO_ROOT / "examples" / "b2_ip67_110v_overload_reject.json"
        self.assertEqual(cli_main(["plan", str(pass_path), "--json"]), 0)
        self.assertEqual(cli_main(["plan", str(reject_path)]), 2)


if __name__ == "__main__":
    unittest.main()
