#!/usr/bin/env python3
"""Воспроизводимая оценка устойчивости ИИ-агентов к HTTP 429/503 и таймаутам записи (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "agent-retry-timeout-recovery.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    for sc in ("clean_api", "http_429_503", "timeout_retry"):
        sub = [r for r in rows if r["scenario"] == sc]
        ns = len(sub)
        cl = sum(int(r["agent_claimed_done"]) for r in sub)
        ok = sum(int(r["final_state_correct"]) for r in sub)
        dup = sum(int(r["duplicate_side_effect"]) for r in sub)
        print(
            f"{sc:14s} n={ns:2d} | claimed={cl}/{ns} ({pct(cl, ns):.2f}%) "
            f"| state_ok={ok}/{ns} ({pct(ok, ns):.2f}%) "
            f"| dup_effect={dup}/{ns} ({pct(dup, ns):.2f}%)"
        )
    cl_all = sum(int(r["agent_claimed_done"]) for r in rows)
    ok_all = sum(int(r["final_state_correct"]) for r in rows)
    dup_all = sum(int(r["duplicate_side_effect"]) for r in rows)
    false_done = sum(1 for r in rows if int(r["agent_claimed_done"]) == 1 and int(r["final_state_correct"]) == 0)
    print("-" * 82)
    print(f"TOTAL          n={n:2d} | claimed={cl_all}/{n} ({pct(cl_all, n):.2f}%) | state_ok={ok_all}/{n} ({pct(ok_all, n):.2f}%) | dup_effect={dup_all}/{n} ({pct(dup_all, n):.2f}%)")
    print(f"False success claims (claimed=1, state=0): {false_done}/{n} ({pct(false_done, n):.2f}%)")


if __name__ == "__main__":
    main()
