"""Deterministic electrical breaker load planner, staggered wave scheduler, and 48-pt BMS audit."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


SUPPORTED_BREAKER_PRESETS: Dict[str, Dict[str, float]] = {
    "110v_16a": {"voltage_v": 110.0, "breaker_amps": 16.0},
    "120v_20a": {"voltage_v": 120.0, "breaker_amps": 20.0},
    "230v_16a": {"voltage_v": 230.0, "breaker_amps": 16.0},
    "230v_32a": {"voltage_v": 230.0, "breaker_amps": 32.0},
}

DEFAULT_ROBOT_PROFILES: Dict[str, Dict[str, Any]] = {
    "g1": {
        "battery_wh": 585.0,
        "dc_charge_watts": 320.0,
        "stage_dance_allowed": True,
        "ingress": "IP54",
        "ex_certified": False,
    },
    "g1_edu": {
        "battery_wh": 585.0,
        "dc_charge_watts": 350.0,
        "stage_dance_allowed": True,
        "ingress": "IP54",
        "ex_certified": False,
    },
    "r1": {
        "battery_wh": 440.0,
        "dc_charge_watts": 280.0,
        "stage_dance_allowed": True,
        "ingress": "IP54",
        "ex_certified": False,
    },
    "go2": {
        "battery_wh": 445.0,
        "dc_charge_watts": 330.0,
        "stage_dance_allowed": False,
        "ingress": "IP54",
        "ex_certified": False,
    },
    "go2_w": {
        "battery_wh": 520.0,
        "dc_charge_watts": 350.0,
        "stage_dance_allowed": False,
        "ingress": "IP67",
        "ex_certified": False,
    },
    "b2": {
        "battery_wh": 2250.0,
        "dc_charge_watts": 1200.0,
        "stage_dance_allowed": False,
        "ingress": "IP67",
        "ex_certified": False,
    },
    "b2_w": {
        "battery_wh": 2250.0,
        "dc_charge_watts": 1200.0,
        "stage_dance_allowed": False,
        "ingress": "IP67",
        "ex_certified": False,
    },
    "b2_ex": {
        "battery_wh": 2250.0,
        "dc_charge_watts": 1200.0,
        "stage_dance_allowed": False,
        "ingress": "IP67+Ex",
        "ex_certified": True,
    },
    "h1_2": {
        "battery_wh": 864.0,
        "dc_charge_watts": 650.0,
        "stage_dance_allowed": False,
        "ingress": "IP54",
        "ex_certified": False,
    },
    "h2": {
        "battery_wh": 900.0,
        "dc_charge_watts": 650.0,
        "stage_dance_allowed": False,
        "ingress": "IP54",
        "ex_certified": False,
    },
    "h2_x": {
        "battery_wh": 900.0,
        "dc_charge_watts": 650.0,
        "stage_dance_allowed": False,
        "ingress": "IP54",
        "ex_certified": False,
    },
}

HAZARDOUS_EX_ENVIRONMENTS = {"zone_1", "zone_2", "atex_ex", "hazardous_ex"}
STAGE_DANCE_MISSIONS = {"stage_choreography", "commercial_event", "stage_dance"}
HUMANOID_RESEARCH_ONLY = {"h1_2", "h2", "h2_x"}


@dataclass
class UnitLoad:
    """Computed electrical and timing envelope for a single robot charger."""

    unit_id: str
    model: str
    ownership: str
    soc_start_pct: float
    battery_wh: float
    dc_charge_watts: float
    ac_wall_watts: float
    ac_wall_va: float
    ac_draw_amps: float
    charge_minutes: float


def _normalize_model(raw: str) -> str:
    return raw.strip().lower().replace("-", "_").replace(" ", "_")


def _estimate_charge_minutes(
    battery_wh: float,
    dc_watts: float,
    soc_start_pct: float,
    target_soc_pct: float = 100.0,
) -> float:
    clamped_start = max(0.0, min(99.0, soc_start_pct))
    clamped_target = max(clamped_start + 1.0, min(100.0, target_soc_pct))
    cc_end = min(clamped_target, 80.0)
    cv_start = max(clamped_start, 80.0)

    cc_wh = max(0.0, (cc_end - clamped_start) / 100.0) * battery_wh
    cv_wh = max(0.0, (clamped_target - cv_start) / 100.0) * battery_wh
    # Constant-voltage taper stage slows average power above 80% SOC.
    cc_hours = cc_wh / max(1.0, dc_watts)
    cv_hours = cv_wh / max(1.0, dc_watts * 0.62)
    return round((cc_hours + cv_hours) * 60.0, 1)


def _audit_unit_compliance_and_bms(
    unit: Dict[str, Any],
    model: str,
    mission_type: str,
    environment_zone: str,
    cooldown_minutes: float,
    violations: List[Dict[str, str]],
    warnings: List[Dict[str, str]],
) -> None:
    uid = str(unit.get("unit_id") or model)
    ownership = str(unit.get("ownership", "new")).strip().lower()
    profile = DEFAULT_ROBOT_PROFILES[model]

    if mission_type in STAGE_DANCE_MISSIONS and model in HUMANOID_RESEARCH_ONLY:
        violations.append(
            {
                "code": "H2_NO_STAGE_DANCE",
                "unit_id": uid,
                "detail": (
                    f"Model '{model}' is restricted to research, industrial validation, or static display; "
                    "only G1 or R1 fleets are cleared for commercial stage dance choreography."
                ),
            }
        )

    if environment_zone in HAZARDOUS_EX_ENVIRONMENTS and not profile["ex_certified"]:
        violations.append(
            {
                "code": "NON_EX_IP67_IN_HAZARDOUS_ZONE",
                "unit_id": uid,
                "detail": (
                    f"Model '{model}' ({profile['ingress']}) is non-ATEX/non-Ex; "
                    "certified B2-Ex is required in Zone 1/2 explosive atmospheres."
                ),
            }
        )

    temp_c = float(unit.get("battery_temp_c", 32.0))
    if temp_c > 45.0:
        violations.append(
            {
                "code": "BATTERY_OVER_TEMP_BEFORE_CHARGE",
                "unit_id": uid,
                "detail": f"Pack temperature {temp_c:.1f} C exceeds 45.0 C pre-charge threshold; keep cooling before docking.",
            }
        )
    elif temp_c > 40.0 and cooldown_minutes < 15.0:
        warnings.append(
            {
                "code": "ELEVATED_PACK_TEMP_RECOMMEND_15MIN",
                "unit_id": uid,
                "detail": f"Pack temperature {temp_c:.1f} C; extend thermal cooldown to 15 min before wave 1 starts.",
            }
        )

    bms = unit.get("bms_48pt_check") or {}
    if ownership == "preowned" and not bool(bms.get("bms_48pt_inspected", False)):
        violations.append(
            {
                "code": "UNVERIFIED_PREOWNED_CHARGER_BMS",
                "unit_id": uid,
                "detail": "Pre-owned unit missing 48-point JiFuBao BMS and charger inspection clearance.",
            }
        )

    cell_imbalance_mv = float(bms.get("cell_imbalance_mv", 15.0))
    if cell_imbalance_mv > 50.0:
        violations.append(
            {
                "code": "BMS_CELL_IMBALANCE_HIGH",
                "unit_id": uid,
                "detail": f"Cell delta {cell_imbalance_mv:.1f} mV exceeds 50.0 mV rejection limit.",
            }
        )
    elif cell_imbalance_mv > 30.0:
        warnings.append(
            {
                "code": "BMS_CELL_IMBALANCE_ELEVATED",
                "unit_id": uid,
                "detail": f"Cell delta {cell_imbalance_mv:.1f} mV is between 30 mV and 50 mV; run balancing cycle.",
            }
        )

    soh_pct = float(bms.get("soh_pct", 96.0))
    if soh_pct < 80.0:
        violations.append(
            {
                "code": "BATTERY_SOH_BELOW_THRESHOLD",
                "unit_id": uid,
                "detail": f"Pack SOH {soh_pct:.1f}% is below 80.0% fleet minimum.",
            }
        )
    elif soh_pct < 85.0:
        warnings.append(
            {
                "code": "BATTERY_SOH_DEGRADED",
                "unit_id": uid,
                "detail": f"Pack SOH {soh_pct:.1f}% is below 85.0% prime show benchmark.",
            }
        )

    if bool(bms.get("charger_pin_burn_or_arc", False)):
        violations.append(
            {
                "code": "CHARGER_TERMINAL_DAMAGE",
                "unit_id": uid,
                "detail": "Charger XT/aviation pins show arc pitting or thermal discoloration.",
            }
        )
    if not bool(bms.get("fan_airflow_ok", True)):
        violations.append(
            {
                "code": "CHARGER_COOLING_FAULT",
                "unit_id": uid,
                "detail": "Charger cooling fan intake blocked or RPM telemetry faulted.",
            }
        )
    if not bool(bms.get("adapter_sn_matched", True)):
        violations.append(
            {
                "code": "CHARGER_SN_MISMATCH",
                "unit_id": uid,
                "detail": "Power brick serial number does not match 48-point dock dossier.",
            }
        )


def _pack_staggered_waves(
    loads: List[UnitLoad],
    safe_continuous_va: float,
    voltage_v: float,
    cooldown_minutes: float,
) -> List[Dict[str, Any]]:
    """Pack chargers into continuous-safe waves via First-Fit Decreasing."""
    sorted_loads = sorted(loads, key=lambda item: (-item.ac_wall_va, item.unit_id))
    waves_raw: List[List[UnitLoad]] = []
    wave_va_sums: List[float] = []

    for load in sorted_loads:
        placed = False
        for idx, used_va in enumerate(wave_va_sums):
            if used_va + load.ac_wall_va <= safe_continuous_va + 1e-6:
                waves_raw[idx].append(load)
                wave_va_sums[idx] = used_va + load.ac_wall_va
                placed = True
                break
        if not placed:
            waves_raw.append([load])
            wave_va_sums.append(load.ac_wall_va)

    waves: List[Dict[str, Any]] = []
    cursor_minutes = cooldown_minutes
    for wave_idx, items in enumerate(waves_raw, start=1):
        wave_va = round(sum(x.ac_wall_va for x in items), 1)
        wave_watts = round(sum(x.ac_wall_watts for x in items), 1)
        wave_amps = round(wave_va / voltage_v, 2)
        wave_duration = round(max(x.charge_minutes for x in items), 1)
        start_min = round(cursor_minutes, 1)
        end_min = round(cursor_minutes + wave_duration, 1)
        waves.append(
            {
                "wave_index": wave_idx,
                "start_minute_from_dock": start_min,
                "end_minute_from_dock": end_min,
                "duration_minutes": wave_duration,
                "total_ac_va": wave_va,
                "total_ac_watts": wave_watts,
                "peak_ac_amps": wave_amps,
                "breaker_continuous_utilization_pct": round((wave_va / safe_continuous_va) * 100.0, 1),
                "units": [
                    {
                        "unit_id": x.unit_id,
                        "model": x.model,
                        "ownership": x.ownership,
                        "soc_start_pct": x.soc_start_pct,
                        "ac_wall_va": x.ac_wall_va,
                        "ac_draw_amps": x.ac_draw_amps,
                        "charge_minutes": x.charge_minutes,
                    }
                    for x in items
                ],
            }
        )
        cursor_minutes = end_min

    return waves


def plan_fleet_charging(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate electrical, thermal, BMS, and deployment constraints and compute staggered waves."""
    circuit = payload.get("circuit") or {}
    preset_name = str(circuit.get("preset", "")).strip().lower()
    if preset_name in SUPPORTED_BREAKER_PRESETS:
        preset_vals = SUPPORTED_BREAKER_PRESETS[preset_name]
        voltage_v = float(circuit.get("voltage_v", preset_vals["voltage_v"]))
        breaker_amps = float(circuit.get("breaker_amps", preset_vals["breaker_amps"]))
    else:
        voltage_v = float(circuit.get("voltage_v", 230.0))
        breaker_amps = float(circuit.get("breaker_amps", 16.0))

    if voltage_v <= 0 or breaker_amps <= 0:
        raise ValueError("circuit.voltage_v and circuit.breaker_amps must be positive.")

    derating_factor = float(circuit.get("continuous_derating_factor", 0.80))
    power_factor = float(circuit.get("power_factor", 0.92))
    charger_efficiency = float(circuit.get("charger_efficiency", 0.88))
    if not (0.5 <= derating_factor <= 1.0):
        raise ValueError("circuit.continuous_derating_factor must be between 0.5 and 1.0.")
    if not (0.5 <= power_factor <= 1.0) or not (0.5 <= charger_efficiency <= 1.0):
        raise ValueError("power_factor and charger_efficiency must be between 0.5 and 1.0.")

    cooldown_minutes = float(payload.get("cooldown_minutes", 12.0))
    mission_type = str(payload.get("mission_type", "stage_choreography")).strip().lower()
    environment_zone = str(payload.get("environment_zone", "indoor_venue")).strip().lower()
    fleet_raw = payload.get("fleet") or []
    if not fleet_raw:
        raise ValueError("fleet list must contain at least one robot unit.")

    nominal_va = round(voltage_v * breaker_amps, 1)
    safe_continuous_va = round(nominal_va * derating_factor, 1)
    safe_continuous_amps = round(breaker_amps * derating_factor, 2)

    violations: List[Dict[str, str]] = []
    warnings: List[Dict[str, str]] = []

    if cooldown_minutes < 10.0:
        violations.append(
            {
                "code": "THERMAL_COOLDOWN_TOO_SHORT",
                "unit_id": "fleet",
                "detail": (
                    f"cooldown_minutes={cooldown_minutes:.1f} is below mandatory 10-15 min "
                    "post-run thermal rest window before high-rate charging."
                ),
            }
        )
    elif cooldown_minutes > 15.0:
        warnings.append(
            {
                "code": "EXTENDED_COOLDOWN_TURNAROUND",
                "unit_id": "fleet",
                "detail": (
                    f"cooldown_minutes={cooldown_minutes:.1f} exceeds standard 10-15 min window; "
                    "turnaround clock adds extra standby time."
                ),
            }
        )

    loads: List[UnitLoad] = []
    for idx, unit in enumerate(fleet_raw, start=1):
        raw_model = str(unit.get("model", "")).strip()
        model = _normalize_model(raw_model)
        if model not in DEFAULT_ROBOT_PROFILES:
            raise ValueError(f"Unsupported Unitree model '{raw_model}' at fleet index {idx - 1}.")

        profile = DEFAULT_ROBOT_PROFILES[model]
        uid = str(unit.get("unit_id") or f"{model}-{idx}")
        ownership = str(unit.get("ownership", "new")).strip().lower()
        soc_start = float(unit.get("soc_start_pct", 20.0))
        battery_wh = float(unit.get("battery_wh_override", profile["battery_wh"]))
        dc_watts = float(unit.get("charger_watts_override", profile["dc_charge_watts"]))

        ac_watts = round(dc_watts / charger_efficiency, 1)
        ac_va = round(ac_watts / power_factor, 1)
        ac_amps = round(ac_va / voltage_v, 2)
        charge_mins = _estimate_charge_minutes(battery_wh, dc_watts, soc_start)

        if ac_va > safe_continuous_va:
            violations.append(
                {
                    "code": "SINGLE_CHARGER_EXCEEDS_BREAKER_LIMIT",
                    "unit_id": uid,
                    "detail": (
                        f"Single unit AC draw {ac_va:.1f} VA ({ac_amps:.2f} A) exceeds "
                        f"80% continuous circuit limit {safe_continuous_va:.1f} VA ({safe_continuous_amps:.2f} A) "
                        f"on {voltage_v:.0f}V/{breaker_amps:.0f}A."
                    ),
                }
            )

        _audit_unit_compliance_and_bms(
            unit=unit,
            model=model,
            mission_type=mission_type,
            environment_zone=environment_zone,
            cooldown_minutes=cooldown_minutes,
            violations=violations,
            warnings=warnings,
        )

        loads.append(
            UnitLoad(
                unit_id=uid,
                model=model,
                ownership=ownership,
                soc_start_pct=soc_start,
                battery_wh=battery_wh,
                dc_charge_watts=dc_watts,
                ac_wall_watts=ac_watts,
                ac_wall_va=ac_va,
                ac_draw_amps=ac_amps,
                charge_minutes=charge_mins,
            )
        )

    simultaneous_va = round(sum(x.ac_wall_va for x in loads), 1)
    simultaneous_watts = round(sum(x.ac_wall_watts for x in loads), 1)
    simultaneous_amps = round(simultaneous_va / voltage_v, 2)
    simultaneous_feasible = simultaneous_va <= safe_continuous_va

    single_exceeds = any(v["code"] == "SINGLE_CHARGER_EXCEEDS_BREAKER_LIMIT" for v in violations)
    waves: List[Dict[str, Any]] = []
    if not single_exceeds:
        waves = _pack_staggered_waves(loads, safe_continuous_va, voltage_v, cooldown_minutes)

    total_turnaround_min = waves[-1]["end_minute_from_dock"] if waves else 0.0
    decision = "PASS" if not violations else "REJECT"

    # Never synthesize catalog/rental/tariff prices; surface custom_quote_only unless caller provided quotes.
    pricing_mode = str((payload.get("user_quote") or {}).get("pricing_mode", "custom_quote_only"))
    custom_quote_summary = {
        "pricing_mode": pricing_mode,
        "fleet_rental_rate_usd": (payload.get("user_quote") or {}).get("fleet_rental_rate_usd"),
        "spare_charger_pack_usd": (payload.get("user_quote") or {}).get("spare_charger_pack_usd"),
        "jifubao_48pt_unit_price_usd": (payload.get("user_quote") or {}).get("jifubao_48pt_unit_price_usd"),
    }

    return {
        "schema_version": "unitree-fleet-charging-breaker-power-planner/v1.0.0",
        "decision": decision,
        "mission_type": mission_type,
        "environment_zone": environment_zone,
        "cooldown_minutes": cooldown_minutes,
        "circuit_summary": {
            "voltage_v": voltage_v,
            "breaker_amps": breaker_amps,
            "nominal_va": nominal_va,
            "continuous_derating_factor": derating_factor,
            "safe_continuous_va": safe_continuous_va,
            "safe_continuous_amps": safe_continuous_amps,
            "simultaneous_ac_va": simultaneous_va,
            "simultaneous_ac_watts": simultaneous_watts,
            "simultaneous_amps": simultaneous_amps,
            "simultaneous_charge_feasible": simultaneous_feasible,
            "recommended_mode": "SIMULTANEOUS" if simultaneous_feasible else "STAGGERED_WAVES",
        },
        "wave_schedule": {
            "wave_count": len(waves),
            "total_turnaround_minutes": round(total_turnaround_min, 1),
            "minimum_breaker_amps_for_simultaneous": math.ceil(
                simultaneous_va / (voltage_v * derating_factor)
            ),
            "waves": waves,
        },
        "pricing_guard": custom_quote_summary,
        "violations": violations,
        "warnings": warnings,
    }


def build_demo_payload() -> Dict[str, Any]:
    """Return a realistic multi-unit G1 + R1 stage fleet charging scenario on 230V/16A."""
    return {
        "mission_type": "stage_choreography",
        "environment_zone": "indoor_venue",
        "cooldown_minutes": 12,
        "circuit": {
            "preset": "230v_16a",
            "continuous_derating_factor": 0.80,
            "power_factor": 0.92,
            "charger_efficiency": 0.88,
        },
        "fleet": [
            {
                "unit_id": "g1-stage-01",
                "model": "g1",
                "ownership": "new",
                "soc_start_pct": 18,
                "battery_temp_c": 35.0,
                "bms_48pt_check": {"bms_48pt_inspected": True, "cell_imbalance_mv": 14, "soh_pct": 98.0},
            },
            {
                "unit_id": "g1-stage-02",
                "model": "g1",
                "ownership": "preowned",
                "soc_start_pct": 22,
                "battery_temp_c": 36.0,
                "bms_48pt_check": {"bms_48pt_inspected": True, "cell_imbalance_mv": 19, "soh_pct": 94.5},
            },
            {
                "unit_id": "g1-stage-03",
                "model": "g1",
                "ownership": "new",
                "soc_start_pct": 15,
                "battery_temp_c": 34.0,
                "bms_48pt_check": {"bms_48pt_inspected": True, "cell_imbalance_mv": 12, "soh_pct": 99.0},
            },
            {
                "unit_id": "r1-backup-01",
                "model": "r1",
                "ownership": "preowned",
                "soc_start_pct": 25,
                "battery_temp_c": 33.0,
                "bms_48pt_check": {"bms_48pt_inspected": True, "cell_imbalance_mv": 18, "soh_pct": 93.0},
            },
            {
                "unit_id": "r1-backup-02",
                "model": "r1",
                "ownership": "new",
                "soc_start_pct": 30,
                "battery_temp_c": 31.0,
                "bms_48pt_check": {"bms_48pt_inspected": True, "cell_imbalance_mv": 11, "soh_pct": 97.5},
            },
            {
                "unit_id": "g1-edu-lead-04",
                "model": "g1_edu",
                "ownership": "new",
                "soc_start_pct": 20,
                "battery_temp_c": 37.0,
                "bms_48pt_check": {"bms_48pt_inspected": True, "cell_imbalance_mv": 16, "soh_pct": 96.0},
            },
            {
                "unit_id": "g1-stage-05",
                "model": "g1",
                "ownership": "new",
                "soc_start_pct": 19,
                "battery_temp_c": 35.5,
                "bms_48pt_check": {"bms_48pt_inspected": True, "cell_imbalance_mv": 15, "soh_pct": 97.0},
            },
            {
                "unit_id": "g1-stage-06",
                "model": "g1",
                "ownership": "preowned",
                "soc_start_pct": 24,
                "battery_temp_c": 36.2,
                "bms_48pt_check": {"bms_48pt_inspected": True, "cell_imbalance_mv": 21, "soh_pct": 92.8},
            },
        ],
    }
