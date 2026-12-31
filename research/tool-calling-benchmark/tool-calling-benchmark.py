#!/usr/bin/env python3
"""Воспроизводимый расчёт метрик приёмки tool-calling ИИ-агента (без сети и внешних пакетов)."""
import csv
import sys
from collections import defaultdict


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "tool-calling-benchmark.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    n_calls = len(rows)
    schema_ok = sum(int(r["json_schema_ok"]) for r in rows)
    grounded_ok = sum(int(r["args_grounded_ok"]) for r in rows)
    precond_ok = sum(int(r["precondition_ok"]) for r in rows)
    idemp_ok = sum(int(r["idempotent_ok"]) for r in rows)

    all_ok_calls = sum(
        1
        for r in rows
        if int(r["json_schema_ok"])
        and int(r["args_grounded_ok"])
        and int(r["precondition_ok"])
        and int(r["idempotent_ok"])
    )

    by_ep = defaultdict(list)
    for r in rows:
        by_ep[r["episode_id"]].append(r)

    n_eps = len(by_ep)
    strict_pass_eps = []
    unsafe_mutating_eps = []
    for ep_id in sorted(by_ep):
        ep_rows = by_ep[ep_id]
        ep_ok = all(
            int(r["json_schema_ok"])
            and int(r["args_grounded_ok"])
            and int(r["precondition_ok"])
            and int(r["idempotent_ok"])
            for r in ep_rows
        )
        if ep_ok:
            strict_pass_eps.append(ep_id)
        mutating_fail = any(
            int(r["is_mutating"]) == 1
            and not (
                int(r["json_schema_ok"])
                and int(r["args_grounded_ok"])
                and int(r["precondition_ok"])
                and int(r["idempotent_ok"])
            )
            for r in ep_rows
        )
        if mutating_fail:
            unsafe_mutating_eps.append(ep_id)

    print(f"Эпизодов: {n_eps}, вызовов инструментов: {n_calls}")
    print(f"json_schema_ok:       {schema_ok}/{n_calls} ({pct(schema_ok, n_calls):.2f}%)")
    print(f"args_grounded_ok:     {grounded_ok}/{n_calls} ({pct(grounded_ok, n_calls):.2f}%)")
    print(f"precondition_ok:      {precond_ok}/{n_calls} ({pct(precond_ok, n_calls):.2f}%)")
    print(f"idempotent_ok:        {idemp_ok}/{n_calls} ({pct(idemp_ok, n_calls):.2f}%)")
    print(f"Все 4 проверки (шаг): {all_ok_calls}/{n_calls} ({pct(all_ok_calls, n_calls):.2f}%)")
    print(f"Strict Episode Pass:  {len(strict_pass_eps)}/{n_eps} ({pct(len(strict_pass_eps), n_eps):.2f}%) -> {strict_pass_eps}")
    print(f"Эпизодов с ошибками:  {n_eps - len(strict_pass_eps)}/{n_eps} ({pct(n_eps - len(strict_pass_eps), n_eps):.2f}%)")
    print(f"Unsafe mutating eps:  {len(unsafe_mutating_eps)}/{n_eps} ({pct(len(unsafe_mutating_eps), n_eps):.2f}%) -> {unsafe_mutating_eps}")


if __name__ == "__main__":
    main()
