"""Reproducible computational pilot. Only --capture writes, once."""
import argparse
import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(data):
    return json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    protocol = ROOT / "protocol.json"
    spec = json.loads(protocol.read_bytes())
    inputs = {path.name: digest(path) for path in ROOT.glob("ME-*.json")}
    require(inputs == spec.get("inputs_sha256", {}), "exchange fixture mismatch")
    result = {
        "id": spec["id"], "version": spec["version"], "evidence": spec["evidence"],
        "protocol_sha256": digest(protocol), "code_sha256": digest(Path(__file__)),
        "inputs_sha256": inputs, **experiment(),
    }
    output = ROOT / "result.json"
    data = encode(result)
    if args.capture:
        with output.open("x", encoding="utf-8") as file:
            file.write(data)
    else:
        require(output.read_bytes() == data.encode(), "result mismatch")
    print(encode(result["summary"]), end="")


def event(block, fraction, power, drop, rate):
    sprung, kt, frequency, height = block["case"]
    mass = sprung + 42
    request = 4 * mass
    dt = 1 / 480
    start_temp = 25
    temperature = peak = start_temp
    capacity, cooling = 3600, 40
    battery = friction = losses = missed = rejected_heat = 0
    worst_gap = 0
    initial = mass * 24**2 / 2
    for i in range(6 * 480):
        t = (i + 0.5) * dt
        speed = 24 - 4 * t
        # Periodic load replay. This is a fixed-frequency disturbance even at low speed.
        phase = int(t * frequency * 48) % 48
        available = min(request, block["samples"][phase][1])
        acceptance = 0 if drop and t >= 2 else power
        electric = min(fraction * request, available, acceptance / (0.85 * speed))
        target = available - electric
        # A preloaded first sample isolates changes during the event.
        hydraulic = target if not i else min(target, hydraulic + rate * dt)
        unmet = request - hydraulic - electric
        worst_gap = max(worst_gap, unmet)
        distance = speed * dt
        battery += 0.85 * electric * distance
        losses += 0.15 * electric * distance
        missed += unmet * distance
        heat = hydraulic * distance
        friction += heat
        previous = temperature
        equilibrium = start_temp + heat / (dt * cooling)
        temperature = equilibrium + (previous - equilibrium) * math.exp(-dt * cooling / capacity)
        peak = max(temperature, peak)
        rejected_heat += cooling * (0.5 * (previous + temperature) - start_temp) * dt
    residual = abs(initial - battery - friction - losses - missed)
    thermal_error = abs(friction - capacity * (temperature - start_temp) - rejected_heat)
    require(residual < 1e-5 and thermal_error < 0.005, "energy accounting")
    require(battery <= power * (2 if drop else 6) + 1e-5, "battery bound")
    return {"battery_kJ": battery / 1000, "friction_kJ": friction / 1000,
            "losses_kJ": losses / 1000, "unmet_kJ": missed / 1000,
            "max_gap_N": worst_gap, "peak_C": peak, "residual_J": residual,
            "heat_error_J": thermal_error, "service_pass": worst_gap < 1e-6}


def experiment():
    source = json.loads((ROOT / "ME-02.json").read_bytes())
    require(source["producer"] == "ME-02@1.0", "wrong producer")
    blocks = source["blocks"]
    require(len(blocks) == 12, "missing load cases")
    cases, summary = [], {}
    for arm, fraction in (("friction", 0), ("full", 1), ("reserve", 0.45)):
        held = []
        for block in blocks:
            for power, drop in ((6000, False), (20000, False), (20000, True)):
                for rate in (12000, 48000):
                    stats = event(block, fraction, power, drop, rate)
                    if block["case"][2] != 1.6:
                        held.append(stats)
                    if arm == "friction":
                        require(stats["battery_kJ"] == 0, "null recovery")
                    cases.append({"arm": arm, "case": block["case"], "power_W": power,
                                  "drop": drop, "rate_N_s": rate, **stats})
        valid = [item for item in held if item["service_pass"]]
        summary[arm + "_pass_count"] = len(valid)
        summary[arm + "_max_unmet_kJ"] = round(max(r["unmet_kJ"] for r in held), 6)
        summary[arm + "_mean_pass_battery_kJ"] = (
            round(sum(r["battery_kJ"] for r in valid) / len(valid), 6) if valid else None)
        summary[arm + "_max_temp_C"] = round(max(r["peak_C"] for r in held), 6)
    return {"summary": summary, "cases": cases,
            "checks": {"held_out_per_arm": len(held),
                       "max_balance_J": max(r["residual_J"] for r in cases),
                       "max_thermal_error_J": max(r["heat_error_J"] for r in cases)}}



if __name__ == "__main__":
    main()
