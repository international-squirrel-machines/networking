#!/usr/bin/env python3
"""Check four-port 10BASE-T repeater measurements offline."""

import argparse
import json
import math
from pathlib import Path
from statistics import median


LINE_RATE_MBPS = 10
RATE_FLOOR_MBPS = 0.99 * LINE_RATE_MBPS
INTEROP_CASES = ("link", "bidirectional_frames", "collision_recovery")
LED_CASES = ("disconnected_port", "sustained_collisions")


def number(value, name, minimum=0, *, inclusive=False):
    if (
        type(value) not in (int, float)
        or not math.isfinite(value)
        or value < minimum
        or (value == minimum and not inclusive)
    ):
        raise ValueError(f"{name} needs a finite value {'at least' if inclusive else 'above'} {minimum}")
    return value


def trials(record, name):
    values = record[name]
    if not isinstance(values, list) or len(values) < 3:
        raise ValueError(f"{name} needs at least three trials")
    return values


def evaluate(data):
    if type(data["synthetic"]) is not bool:
        raise ValueError("synthetic must be a boolean")
    for name in ("device", "profile"):
        if not isinstance(data[name], str) or not data[name].strip():
            raise ValueError(f"{name} must be nonempty text")

    frame_bytes = data["frame_bytes"]
    if type(frame_bytes) is not int or not 64 <= frame_bytes <= 1518:
        raise ValueError("frame_bytes must be an integer from 64 to 1518")

    wire_rates = []
    lossless = True
    for trial in trials(data, "single_sender"):
        sent, received = trial["sent_frames"], trial["received_frames"]
        if type(sent) is not int or type(received) is not int or not 0 <= received <= sent:
            raise ValueError("single-sender counts must be nonnegative integers with received <= sent")
        duration = number(trial["seconds"], "single-sender duration")
        wire_rates.append(received * (frame_bytes + 20) * 8 / duration / 1_000_000)
        lossless = lossless and sent == received

    # Compare per-trial p99 delays and loaded wall power against strict ceilings.
    delays = [number(value, "p99 repeat delay") for value in trials(data, "repeat_p99_us")]
    powers = [number(value, "loaded power") for value in trials(data, "loaded_w")]

    goodput = []
    recovery = []
    for trial in trials(data, "two_senders"):
        rate = number(trial["frame_goodput_mbps"], "two-sender frame goodput", inclusive=True)
        if rate > LINE_RATE_MBPS or type(trial["recovered"]) is not bool:
            raise ValueError("two-sender goodput cannot exceed line rate and recovery must be boolean")
        goodput.append(rate)
        recovery.append(trial["recovered"])

    peers = data["peers"]
    if not isinstance(peers, list) or len(peers) < 2:
        raise ValueError("peers must record at least two independent implementations")
    implementations = set()
    interop = []
    for peer in peers:
        identity = peer["implementation"]
        if not isinstance(identity, str) or not identity.strip():
            raise ValueError("implementation must identify the tested peer")
        identity = identity.strip().casefold()
        if identity in implementations:
            raise ValueError("peer implementations must be distinct")
        implementations.add(identity)

        ports = peer["ports"]
        if set(ports) != {"1", "2", "3", "4"}:
            raise ValueError("each implementation needs results for ports 1 through 4")
        for cases in ports.values():
            outcomes = [cases[name] for name in INTEROP_CASES]
            if any(type(outcome) is not bool for outcome in outcomes):
                raise ValueError("interoperability outcomes must be boolean")
            interop.extend(outcomes)

    led_times = {
        name: [number(value, name, inclusive=True) for value in trials(data["led_seconds"], name)]
        for name in LED_CASES
    }
    checks = {
        "single_sender_line_rate": lossless and all(
            RATE_FLOOR_MBPS <= rate <= 1.01 * LINE_RATE_MBPS for rate in wire_rates
        ),
        "repeat_delay": max(delays) < 5,
        "loaded_power": max(powers) < 3,
        "interoperability": all(interop),
        "led_diagnostics": all(max(times) < 30 for times in led_times.values()),
    }
    return {
        "synthetic": data["synthetic"],
        "checks": checks,
        "targets_met": all(checks.values()),
        "single_sender_wire_mbps": wire_rates,
        "peak_p99_repeat_delay_us": max(delays),
        "peak_loaded_w": max(powers),
        "two_sender_median_frame_goodput_mbps": median(goodput),
        "two_sender_recovery": recovery,
        "slowest_led_seconds": {name: max(times) for name, times in led_times.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    try:
        report = evaluate(json.loads(args.results.read_text(encoding="utf-8")))
    except (OSError, KeyError, TypeError, ValueError, AttributeError, OverflowError) as error:
        parser.exit(2, f"Invalid results: {error}\n")
    print(json.dumps(report, indent=2))
    return 0 if report["targets_met"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
