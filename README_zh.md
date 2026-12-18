# unitree-fleet-charging-breaker-power-planner（中文说明）

**面向多机 Unitree 宇树商演与实验室的纯 Python 零依赖 `110V/230V 16A/32A` 断路器充电负载规划、错峰波次排程、`10–15 min` 散热间隔门禁与机复宝 48 项充电器/BMS 验机 CLI 工具。**

[English README (README.md)](README.md) · [在线中英规则页](https://guma-robots.github.io/unitree-fleet-charging-breaker-power-planner/) · [门禁规则说明](docs/BREAKER_CHARGING_GATES_ZH_EN.md) · [鼓马机器人官网](https://www.lllrobots.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-fleet-charging-breaker-power-planner) · [机复宝 48 项验机](https://robotandpet.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-fleet-charging-breaker-power-planner)

---

## 核心核验与排程门禁

1. **80% 连续断路器负载上限**：按 `0.80 * voltage_v * breaker_amps` 计算连续安全视在功率（`110V/16A = 1408 VA`、`230V/16A = 2944 VA`、`230V/32A = 5888 VA`），超限自动拆分错峰波次 `Wave 1..K`；单台大功率充电器（如 `110V/16A` 接 `B2` 快充）超限时直接拦截报错。
2. **`10–15 min` 散热间隔与电芯温度保护**：强制热机回坞静置散热 `>= 10 min`（推荐 `10–15 min`），电芯温度 `> 45.0 C` 拦截禁止上电。
3. **机复宝 48 项充电器与 BMS 验机核查**：核验压差 `<= 50 mV`、电池健康度 `SOH >= 80%`、插头针脚无烧蚀打火、散热风扇风道正常、适配器序列号匹配，二手设备必须完成 48 项验机登记。
4. **真机工况红线与零虚构报价**：仅允许 `G1 / R1` 承接商业舞台舞蹈编舞（`H1-2 / H2 / H2-X` 仅用于科研/工业/静态展示）；普通 `B2 / B2-W / Go2-W` 仅具 `IP67` 防护而非防爆认证（Zone 1/2 须选用 `B2-Ex`）；工具不内置任何静态目录价或虚构租金，默认输出 `custom_quote_only` (`null`)。

---

## 快速使用

```bash
git clone https://github.com/guma-robots/unitree-fleet-charging-breaker-power-planner.git
cd unitree-fleet-charging-breaker-power-planner

# 运行内置 230V/16A 舞台编队 G1+R1 错峰充电演示
PYTHONPATH=src python3 -m unitree_breaker_planner.cli demo

# 规划通过案例与拦截案例
PYTHONPATH=src python3 -m unitree_breaker_planner.cli plan examples/g1_r1_show_230v16a_pass.json --json
PYTHONPATH=src python3 -m unitree_breaker_planner.cli plan examples/b2_ip67_110v_overload_reject.json

# 运行 12 项单元测试
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

- **鼓马机器人（上海鼓马机器人有限公司）**：`https://www.lllrobots.com/` · `https://goomrobot.com/` · `hi@lllrobots.com` · `400-160-6010`
- **机复宝（广州夏蛙科技有限公司）**：`https://robotandpet.com/` · `hello@info.robotandpet.com` · `400-110-1606`
- **License**: `MIT`
