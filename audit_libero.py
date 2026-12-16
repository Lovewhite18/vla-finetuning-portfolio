"""Audit a plain-text LIBERO evaluation summary using only the standard library."""
import argparse
from decimal import Decimal, InvalidOperation
from pathlib import Path
import json
import re


def audit(log, tasks, trials_per_task):
    if tasks < 1 or trials_per_task < 1:
        raise ValueError("task and trial counts must be positive")

    def fields(label, pattern):
        return re.findall(rf"^{re.escape(label)}\s*({pattern})\s*$",
                          log, flags=re.MULTILINE)

    def agrees(token, numerator, denominator):
        observed = Decimal(token)
        expected = Decimal(numerator) / Decimal(denominator)
        return abs(observed - expected) <= Decimal("0.5").scaleb(
            observed.as_tuple().exponent)

    def one_count(label):
        values = fields(label, r"\d+")
        if len(values) != 1:
            raise ValueError(f"expected exactly one {label} field")
        return int(values[0])

    number = r"[0-9]+(?:\.[0-9]+)?"
    task_markers = list(re.finditer(
        rf"^Current task success rate:[ \t]*({number})[ \t]*\r?$",
        log, flags=re.MULTILINE))
    rates = [m.group(1) for m in task_markers]
    if len(rates) != tasks:
        raise ValueError(f"expected {tasks} task summaries, got {len(rates)}")
    counts = []
    last = 0
    parsed_outcomes = 0
    for rate, marker in zip(rates, task_markers):
        if not 0 <= Decimal(rate) <= 1:
            raise ValueError(f"task rate out of range: {rate}")
        outcomes = re.findall(r"^Success:[ \t]*(True|False)[ \t]*\r?$",
                              log[last:marker.start()], flags=re.MULTILINE)
        last = marker.end()
        if outcomes:
            if (len(outcomes) != trials_per_task or
                    not agrees(rate, outcomes.count("True"), trials_per_task)):
                raise ValueError("episode outcomes disagree with task summary")
            parsed_outcomes += len(outcomes)
            counts.append(outcomes.count("True"))
            continue
        nearest = int((Decimal(rate) * trials_per_task).to_integral_value())
        if not agrees(rate, nearest, trials_per_task):
            raise ValueError(f"task rate incompatible with trial count: {rate}")
        # A rounded summary must uniquely determine the integer count.
        if any(0 <= neighbor <= trials_per_task and
               agrees(rate, neighbor, trials_per_task)
               for neighbor in (nearest - 1, nearest + 1)):
            raise ValueError(f"task rate too imprecise: {rate}")
        counts.append(nearest)
    if parsed_outcomes not in (0, tasks * trials_per_task):
        raise ValueError("only some tasks contain explicit episode outcomes")
    if re.search(r"^Success:", log[last:], flags=re.MULTILINE):
        raise ValueError("extra episode outcomes after the final task summary")
    episodes = one_count("Total episodes:")
    successes = one_count("Total successes:")
    if episodes != tasks * trials_per_task or successes != sum(counts):
        raise ValueError("final episode/success totals disagree with task summaries")
    overall = re.findall(
        rf"^Overall success rate:[ \t]*({number})(?:[ \t]+\(({number})%\))?[ \t]*\r?$",
        log, flags=re.MULTILINE)
    if (len(overall) != 1 or not agrees(overall[0][0], successes, episodes)
            or (overall[0][1] and not agrees(overall[0][1], successes * 100, episodes))):
        raise ValueError("missing or inconsistent overall rate")
    return {"episodes": episodes, "successes": successes,
            "per_task_successes": counts, "success_rate": successes / episodes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--tasks", type=int, required=True)
    parser.add_argument("--trials-per-task", type=int, required=True)
    args = parser.parse_args()
    try:
        result = audit(args.log.read_text(encoding="utf-8-sig"),
                       args.tasks, args.trials_per_task)
    except (OSError, UnicodeError, InvalidOperation, ValueError) as error:
        parser.exit(1, f"audit failed: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
