import sys
sys.path.insert(0, "research")
import arma_half_life_pools as m, parquet_io
P = parquet_io.read_parquet("output/research/purity_pairs_pit_k2_clean.parquet")
P = P[P.tf_label == "1D"]
r = P.iloc[0]
W, err = m._one((r.symbol_a, r.symbol_b, r.eligible_from, "k2"))
print("ERR", err) if err else print("windows", len(W), "recorded_is_used", W.recorded_is_used.iloc[0], "reproduces_a8_file", W.reproduces_a8_file.iloc[0])
