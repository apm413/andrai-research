import csv
import sys
from collections import defaultdict


def pct(num: int, den: int) -> float:
    return (num / den * 100.0) if den else 0.0


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "asr-domain-terminology-boost-wer.csv"
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    def summarize(subset):
        n_utt = len(subset)
        n_term_utt = sum(int(r["has_term"]) for r in subset)
        n_ctrl_utt = n_utt - n_term_utt
        total_words = sum(int(r["total_words"]) for r in subset)
        entity_words = sum(int(r["entity_words"]) for r in subset)

        res = {
            "n_utt": n_utt,
            "n_term_utt": n_term_utt,
            "n_ctrl_utt": n_ctrl_utt,
            "total_words": total_words,
            "entity_words": entity_words,
        }
        for mode in ("baseline", "naive", "scoped"):
            we = sum(int(r[f"{mode}_word_err"]) for r in subset)
            ee = sum(int(r[f"{mode}_entity_err"]) for r in subset)
            ft = 0 if mode == "baseline" else sum(int(r[f"{mode}_false_trigger"]) for r in subset)
            ctrl_ft = 0 if mode == "baseline" else sum(
                int(r[f"{mode}_false_trigger"]) for r in subset if int(r["has_term"]) == 0
            )
            res[mode] = {
                "word_err": we,
                "entity_err": ee,
                "wer": pct(we, total_words),
                "ewer": pct(ee, entity_words),
                "false_trigger": ft,
                "ctrl_ft": ctrl_ft,
                "ctrl_ft_rate": pct(ctrl_ft, n_ctrl_utt),
            }
        return res

    by_stratum = defaultdict(list)
    for r in rows:
        by_stratum[r["stratum"]].append(r)

    print("=== SUMMARY BY STRATUM ===")
    for st in ("medical", "it_api", "ru_abbrev"):
        s = summarize(by_stratum[st])
        print(
            f"{st}: n={s['n_utt']} (term={s['n_term_utt']}, ctrl={s['n_ctrl_utt']}), "
            f"words={s['total_words']}, ent={s['entity_words']}"
        )
        for m in ("baseline", "naive", "scoped"):
            d = s[m]
            print(
                f"  {m:8s} | WER={d['word_err']}/{s['total_words']} ({d['wer']:.2f}%) "
                f"| E-WER={d['entity_err']}/{s['entity_words']} ({d['ewer']:.2f}%) "
                f"| FT={d['false_trigger']} (ctrl={d['ctrl_ft']}/{s['n_ctrl_utt']}={d['ctrl_ft_rate']:.2f}%)"
            )

    print("\n=== OVERALL ===")
    ov = summarize(rows)
    print(
        f"total: n={ov['n_utt']} (term={ov['n_term_utt']}, ctrl={ov['n_ctrl_utt']}), "
        f"words={ov['total_words']}, ent={ov['entity_words']}"
    )
    for m in ("baseline", "naive", "scoped"):
        d = ov[m]
        print(
            f"  {m:8s} | WER={d['word_err']}/{ov['total_words']} ({d['wer']:.2f}%) "
            f"| E-WER={d['entity_err']}/{ov['entity_words']} ({d['ewer']:.2f}%) "
            f"| FT={d['false_trigger']} (ctrl={d['ctrl_ft']}/{ov['n_ctrl_utt']}={d['ctrl_ft_rate']:.2f}%)"
        )

    b_wer, n_wer, s_wer = ov["baseline"]["wer"], ov["naive"]["wer"], ov["scoped"]["wer"]
    b_ewer, n_ewer, s_ewer = ov["baseline"]["ewer"], ov["naive"]["ewer"], ov["scoped"]["ewer"]
    print("\n=== RELATIVE REDUCTIONS VS BASELINE ===")
    print(f"naive  WER delta:  {pct(ov['naive']['word_err'] - ov['baseline']['word_err'], ov['baseline']['word_err']):+.2f}% ({n_wer - b_wer:+.2f} pp)")
    print(f"scoped WER delta:  {pct(ov['scoped']['word_err'] - ov['baseline']['word_err'], ov['baseline']['word_err']):+.2f}% ({s_wer - b_wer:+.2f} pp)")
    print(f"naive  E-WER delta:{pct(ov['naive']['entity_err'] - ov['baseline']['entity_err'], ov['baseline']['entity_err']):+.2f}% ({n_ewer - b_ewer:+.2f} pp)")
    print(f"scoped E-WER delta:{pct(ov['scoped']['entity_err'] - ov['baseline']['entity_err'], ov['baseline']['entity_err']):+.2f}% ({s_ewer - b_ewer:+.2f} pp)")
    # Verify non-entity word errors
    for m in ("baseline", "naive", "scoped"):
        non_ent_err = ov[m]["word_err"] - ov[m]["entity_err"]
        non_ent_words = ov["total_words"] - ov["entity_words"]
        print(f"non-entity WER ({m:8s}): {non_ent_err}/{non_ent_words} ({pct(non_ent_err, non_ent_words):.2f}%)")


if __name__ == "__main__":
    main()
