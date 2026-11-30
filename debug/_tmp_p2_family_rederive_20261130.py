"""
Re-derive the P2 share-class family after the 2026-11-30 install of six by-PERMNO legs (41217, 17778, 81073, 89303, 80169,
85344). Same function the P2 placebo / null use (p2_placebo_power.families); counts only, no test statistic.
Compares with the pre-install label map (wrds_label_permno_final_before_20261113.parquet) by running families() on the
old map, so the difference is the install and nothing else.
Run on CachyOS: .venv/bin/python debug/_tmp_p2_family_rederive_20261130.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))

import p2_placebo_power as pp  # noqa: E402
import p2_share_class_family as fam  # noqa: E402

SRC = os.path.join(ROOT, "output", "cache", "wrds")
NEW = {41217, 17778, 81073, 89303, 80169, 85344}


def summary(fams, labels):
    out = {"legs": len(labels)}
    for k, F in fams.items():
        pairs = {pr for v in F.values() for pr in v}
        out[f"{k}_pair_years"] = sum(map(len, F.values()))
        out[f"{k}_pairs"] = len(pairs)
    return out


def main():
    fams, labels = pp.families(SRC)
    now = summary(fams, labels)
    # the same derivation on the pre-install map: point permno_labels at the backup
    from data_wrds import label_permno_map
    orig = pp.permno_labels
    old_by_p = fam.permno_labels(SRC, label_permno_map(os.path.join(SRC, "wrds_label_permno_final_before_20261113.parquet")))
    pp.permno_labels = lambda src: old_by_p
    try:
        fams0, labels0 = pp.families(SRC)
    finally:
        pp.permno_labels = orig
    before = summary(fams0, labels0)
    print("before install:", before)
    print("after install: ", now)
    for k in ("gated", "kept", "ungated"):
        add = {pr for v in fams[k].values() for pr in v} - {pr for v in fams0[k].values() for pr in v}
        gone = {pr for v in fams0[k].values() for pr in v} - {pr for v in fams[k].values() for pr in v}
        print(f"{k}: pairs added {sorted(add)}; removed {sorted(gone)}")
        new_years = {y: [pr for pr in v if set(pr) & NEW] for y, v in fams[k].items()}
        print(f"  {k} pair-years with a new leg: {sum(map(len, new_years.values()))} "
              f"(years {min([y for y, v in new_years.items() if v], default=None)}-"
              f"{max([y for y, v in new_years.items() if v], default=None)})")
    gl = {pr for v in fams["gated"].values() for pr in v}
    print("gated pairs:", sorted((labels[a], labels[b]) for a, b in gl))
    print("new legs' labels:", {p: labels.get(p) for p in NEW})


if __name__ == "__main__":
    main()
