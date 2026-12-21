# unitree-fleet-charging-breaker-power-planner

<!-- JIFUBAO_TOP_DESK:START -->
> **Direct Hardware & Engineering Desk**: WhatsApp [**`+86 199 0379 9558`**](https://wa.me/8619903799558) | [**Direct Quote & Email Desk**](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-fleet-charging-breaker-power-planner) | CN `400-160-6010` / Used `400-110-1606`
> **New Unitree Export & Event Rental (EXW-DDP, custom quote)**: [**goomrobot.com Wholesale Quote**](https://goomrobot.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-fleet-charging-breaker-power-planner) | [**Event Rental**](https://goomrobot.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-fleet-charging-breaker-power-planner) *(H1-2/H2/H2-X research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export**: [**JiFuBao (`robotandpet.com`) 48-Pt Video Inspection**](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-fleet-charging-breaker-power-planner) | [**Unitree Stock Guide**](https://robotandpet.com/guides/brand-unitree.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-fleet-charging-breaker-power-planner)
> **Custom Dev & Shanghai Showroom**: [**Venue Power & Showroom Fleet Deployment Dev**](https://www.lllrobots.com/studio.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-fleet-charging-breaker-power-planner) | [**Book Shanghai Showroom Visit**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-fleet-charging-breaker-power-planner)

| Quick Spec | Verified Engineering Scope |
|---|---|
| **Target Hardware** | Unitree G1 / R1 / Go2 / B2 multi-unit charging racks *(B2/B2-W standard IP67 != B2-Ex)* |
| **Core Stack** | 110V/220V circuit breaker load, NEC 80% rule & charger stagger planner |
| **Local Verification** | `python3 -m unittest discover -s tests` |
<!-- JIFUBAO_TOP_DESK:END -->

**Zero-dependency Python 3.9+ `110V/230V 16A/32A` breaker load calculator, staggered charging wave scheduler, `10-15 min` thermal cooldown guard, and 48-point JiFuBao charger/BMS acceptance CLI for multi-unit Unitree fleets.**

[中文说明 (README_zh.md)](README_zh.md) · [Bilingual Breaker & BMS Guide](https://guma-robots.github.io/unitree-fleet-charging-breaker-power-planner/) · [GitHub Pages Spec](docs/BREAKER_CHARGING_GATES_ZH_EN.md) · [GUMA Robots](https://www.lllrobots.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-fleet-charging-breaker-power-planner) · [JiFuBao 48-Pt Pre-Owned](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-fleet-charging-breaker-power-planner)

---


<!-- R49_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_fleet_choreography_sync.webp" alt="Unitree multi-robot show fleet charging planning 2026"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-fleet-charging-breaker-power-planner">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://robotandpet.com/api/v1/assets/real-shots/g1-edu-hz-head.webp" alt="Unitree G1 EDU 48-point BMS & charger check"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-fleet-charging-breaker-power-planner">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-fleet-charging-breaker-power-planner">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-fleet-charging-breaker-power-planner.git &amp;&amp; cd unitree-fleet-charging-breaker-power-planner &amp;&amp; PYTHONPATH=src python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-fleet-charging-breaker-power-planner"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-fleet-charging-breaker-power-planner"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-fleet-charging-breaker-power-planner"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-fleet-charging-breaker-power-planner"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R49_2026_VISUAL_HERO:END -->
## Why Stage & Lab Teams Trip Venue Breakers

Plugging 6 to 8 Unitree `G1` / `R1` / `Go2` / `B2` chargers into one `230V 16A` backstage power strip or a `110V 16A` hotel conference outlet trips breakers halfway through rehearsals. High-rate charging straight after a hot routine (`> 45 C` pack temperature) or skipping 48-point pre-owned BMS checks also accelerates cell imbalance.

This offline tool computes safe `80%` continuous breaker ceilings, packs robots into staggered waves, enforces the `10-15 min` thermal cooldown window, and verifies JiFuBao 48-point charger and BMS inspection limits.

---

## Electrical, Thermal & Deployment Gates

| Gate | Rule Summary | Outcome |
|---|---|---|
| `80%` Breaker Continuous Ceiling | Caps wave total apparent power at `0.80 * voltage_v * breaker_amps` (`110V/16A = 1408 VA`, `230V/16A = 2944 VA`, `230V/32A = 5888 VA`) | Staggered waves or `REJECT` (`SINGLE_CHARGER_EXCEEDS_BREAKER_LIMIT`) |
| `10-15 min` Thermal Cooldown | Enforces `cooldown_minutes >= 10` before Wave 1 starts and blocks packs above `45.0 C` | `REJECT` (`THERMAL_COOLDOWN_TOO_SHORT`, `BATTERY_OVER_TEMP_BEFORE_CHARGE`) |
| 48-Pt Charger & BMS Check | Audits `cell_imbalance_mv <= 50 mV`, `soh_pct >= 80%`, terminal arc pins, cooling fan airflow, adapter SN match, and pre-owned `bms_48pt_inspected` | `REJECT` on defect (`BMS_CELL_IMBALANCE_HIGH`, `UNVERIFIED_PREOWNED_CHARGER_BMS`, etc.) |
| `H2` & `IP67` Truthfulness | Blocks `H1-2` / `H2` / `H2-X` from commercial stage dance (`G1` / `R1` only); blocks standard `IP67` `B2` / `Go2-W` in Ex Zone 1/2 (`B2-Ex` required) | `REJECT` (`H2_NO_STAGE_DANCE`, `NON_EX_IP67_IN_HAZARDOUS_ZONE`) |
| Pricing Guard | Zero static MSRP or rental fee tables (`pricing_mode: "custom_quote_only"` by default unless `user_quote` is supplied) | Clean `null` quote fields |

---

## Quick Start

```bash
git clone https://github.com/guma-robots/unitree-fleet-charging-breaker-power-planner.git
cd unitree-fleet-charging-breaker-power-planner

# Run built-in 230V/16A G1 + R1 stage fleet demo
PYTHONPATH=src python3 -m unitree_breaker_planner.cli demo

# Plan passing 8-robot stage fleet & inspect rejecting 110V/16A + Ex-zone case
PYTHONPATH=src python3 -m unitree_breaker_planner.cli plan examples/g1_r1_show_230v16a_pass.json --json
PYTHONPATH=src python3 -m unitree_breaker_planner.cli plan examples/b2_ip67_110v_overload_reject.json

# Run 12 unit tests
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## Custom Fleet Supply, Stage Shows & 48-Point Pre-Owned Audits

- **Unitree Fleet Delivery, Show Rigging & Telemetry (GUMA Robots)**: [Robots Studio Demo](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-fleet-charging-breaker-power-planner) · [Motion Studio Demo](https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-fleet-charging-breaker-power-planner) · [DAQ Center Demo](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-fleet-charging-breaker-power-planner) · [GoOM Robot](https://goomrobot.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-fleet-charging-breaker-power-planner)
- **48-Point Pre-Owned Charger/BMS Inspection & Valuation (JiFuBao)**: [robotandpet.com](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-fleet-charging-breaker-power-planner)
- **Contact**: `hi@lllrobots.com` · `hello@info.robotandpet.com` · WhatsApp `+86 199 0379 9558`

License: `MIT`
