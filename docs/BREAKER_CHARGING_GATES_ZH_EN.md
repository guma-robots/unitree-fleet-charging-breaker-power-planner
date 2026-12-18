# Breaker Charging & 48-Pt BMS Gates (EN / ZH)

## 1. Continuous Circuit Derating (`80%` Rule)

- `110V / 16A` (1,760 VA nominal) -> `1,408 VA` (`12.80 A`) continuous ceiling.
- `120V / 20A` (2,400 VA nominal) -> `1,920 VA` (`16.00 A`) continuous ceiling.
- `230V / 16A` (3,680 VA nominal) -> `2,944 VA` (`12.80 A`) continuous ceiling.
- `230V / 32A` (7,360 VA nominal) -> `5,888 VA` (`25.60 A`) continuous ceiling.

Note: `B2` / `B2-W` / `B2-Ex` fast chargers (`1,200 W DC` ~= `1,482 VA AC` wall draw at `0.88` efficiency and `0.92` PF) exceed a single `110V / 16A` continuous ceiling (`1,408 VA`) and require a `120V / 20A`, `230V / 16A`, or `230V / 32A` branch circuit.

## 2. Mandatory `10-15 min` Thermal Cooldown & 48-Pt BMS Audit

- Allow `10-15 min` off-load rest after dynamic locomotion or patrol before Wave 1 starts.
- Do not dock packs above `45.0 C`.
- Pre-owned units must pass JiFuBao 48-point checks (`cell_imbalance_mv <= 50 mV`, `soh_pct >= 80%`, clean pins, working charger fan, matched adapter SN).

## 3. Fleet Compliance Boundaries

- Commercial stage choreography: `G1` / `R1` only (`H1-2` / `H2` / `H2-X` are restricted to research, industrial validation, or static display).
- Hazardous Zone 1 / Zone 2 atmospheres: `B2-Ex` required (standard `B2`, `B2-W`, and `Go2-W` are `IP67` dust/water rated only, not Ex-certified).
- Zero static catalog pricing: default output leaves quote fields as `null` under `custom_quote_only`.
