"""E64 ADDENDUM (unregistered diagnostic, run after the verdict) — the B20 denominator effect on the
per-wave counter-moving screens, and a correction owed against PAPER_DRAFT_v6.md section 8.1.

v6 section 8.1 quotes fin34c's per-wave cross-sectional screen as
    +0.028/-0.122 (2014) -> -0.419/-0.323 (2017) -> -0.690/-0.367 (2021) -> -0.552/-0.486 (2024)
and concludes "the cross-sectional relationship starts orthogonal and is counter-moving by 2017".
That series is computed on WHOEVER REPORTS IN EACH WAVE. E64's primary holds one 71-economy set fixed
in all four waves (B20). This file prints both, side by side, for all three standing keeps.
"""
import numpy as np
import pandas as pd

from harness import Findex

WAVES = [2014, 2017, 2021, 2024]
FAMILY = ["fin34c", "fin22d", "fin32_n33_34c"]
NEED = ["fin34c", "fin22d", "fin32_n33_34c", "fin31d", "g20_any", "account_t_d", "pop_adult"]
BAR = 0.30


def wc(x, y, w):
    return Findex.weighted_corr(x, y, w)[0]


def uc(x, y):
    m = pd.notna(x) & pd.notna(y)
    return float(np.corrcoef(x[m], y[m])[0, 1])


def main():
    fx = Findex()
    dev = fx.pan_dev
    sets = {y: set(dev[dev["year"] == y].set_index("countrynewwb").dropna(subset=NEED).index)
            for y in WAVES}
    common = set.intersection(*sets.values())
    print("=" * 110)
    print("E64 ADDENDUM — B20: the per-wave screen on WHOEVER REPORTS vs on ONE FIXED SET")
    print("=" * 110)
    print("fixed set = %d economies present in all four waves\n" % len(common))
    for c in FAMILY:
        print("  %s   (vs g20_any)" % c)
        nb_ok = b_ok = 0
        for y in WAVES:
            d = dev[dev["year"] == y].set_index("countrynewwb").dropna(
                subset=[c, "g20_any", "pop_adult"])
            b = d.loc[[e for e in d.index if e in common]]
            rw_u, ru_u = wc(d[c] * 100, d["g20_any"] * 100, d["pop_adult"]), uc(d[c] * 100,
                                                                               d["g20_any"] * 100)
            rw_b, ru_b = wc(b[c] * 100, b["g20_any"] * 100, b["pop_adult"]), uc(b[c] * 100,
                                                                               b["g20_any"] * 100)
            nb_ok += (rw_u <= -BAR) and (ru_u <= -BAR)
            b_ok += (rw_b <= -BAR) and (ru_b <= -BAR)
            print("     %d  unbalanced n=%2d %+.3f/%+.3f      balanced n=%2d %+.3f/%+.3f"
                  % (y, len(d), rw_u, ru_u, len(b), rw_b, ru_b))
        print("     waves clearing both lenses at the bar (point estimates only): "
              "unbalanced %d of 4, balanced %d of 4\n" % (nb_ok, b_ok))
    print("The six economies that report these items through 2021 and not in 2024 are the same "
          "release block\nB20/E53 identified: China, Iran, Ukraine, Algeria, Mauritius (+ the "
          "per-item variation). They do not\nchange E64's verdict -- no item clears all four waves "
          "on either set -- but they roughly DOUBLE the\nweighted correlation in the earlier waves, "
          "and v6 section 8.1's quoted series is the unbalanced one.")


if __name__ == "__main__":
    main()
