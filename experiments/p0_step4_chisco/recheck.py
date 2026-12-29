"""Chisco dataset checks that need no cloud volume (runs locally, reads OpenNeuro directly).

1. Category clustering of the presentation order: the observed rate at which consecutive
   sentences share a category, against the rate expected if each block's own sentences were
   shuffled within the block (exact expectation and a Monte Carlo check).
2. Truncated EDF files: for every participant and run, the duration declared in the EDF header
   (number of data records x record duration) against the duration actually held in the file
   (file size minus header, divided by the record size). Only header bytes are downloaded.

Usage:  python experiments/p0_step4_chisco/recheck.py [--cache DIR]
Writes results/order_clustering.json and results/edf_truncation.csv next to this script.
"""
import argparse
import csv
import json
import pathlib
import re
import urllib.request

import numpy as np
import pandas as pd

S3 = "https://s3.amazonaws.com/openneuro.org/ds005170"
SNAPSHOT = "1.1.2"  # current snapshot; the truncated files are identical in 1.0.1 and 1.1.0
SUBJECTS = ("sub-01", "sub-02", "sub-03")
N_BLOCKS = 45
OUT = pathlib.Path(__file__).parent / "results"


def graphql_files(tree=None):
    t = "null" if tree is None else '"%s"' % tree
    q = '{ snapshot(datasetId:"ds005170", tag:"%s"){ files(tree:%s){filename directory id} } }' % (SNAPSHOT, t)
    req = urllib.request.Request("https://openneuro.org/crn/graphql", json.dumps({"query": q}).encode(),
                                 {"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["data"]["snapshot"]["files"]


def list_edfs():
    """(subject, session, run, url) for every imagine-task EDF of the analysed participants.
    Session boundaries differ between participants, so files are listed rather than guessed."""
    out = []
    for s in graphql_files():
        if s["filename"] not in SUBJECTS:
            continue
        for ses in graphql_files(s["id"]):
            for d in graphql_files(ses["id"]):
                if d["filename"] != "eeg":
                    continue
                for f in graphql_files(d["id"]):
                    m = re.search(r"_run-(\d+)_eeg\.edf$", f["filename"])
                    if m:
                        url = f"{S3}/{s['filename']}/{ses['filename']}/eeg/{f['filename']}"
                        out.append((s["filename"], ses["filename"], int(m.group(1)), url))
    return sorted(out)


def get_range(url, start, stop):
    req = urllib.request.Request(url, headers={"Range": f"bytes={start}-{stop - 1}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        total = int(r.headers["Content-Range"].split("/")[1])
        return r.read(), total


def edf_durations(url):
    head, size = get_range(url, 0, 256)
    header_bytes = int(head[184:192])
    n_records = int(head[236:244])
    record_s = float(head[244:252])
    ns = int(head[252:256])
    sig, _ = get_range(url, 256, header_bytes)
    off = 216 * ns  # labels, transducer, units, phys/dig min/max, prefiltering precede samples/record
    spr = [int(sig[off + 8 * i: off + 8 * (i + 1)]) for i in range(ns)]
    record_bytes = 2 * sum(spr)
    held = (size - header_bytes) // record_bytes
    return dict(file_bytes=size, n_signals=ns, records_declared=n_records, records_held=held,
                declared_s=round(n_records * record_s, 1), held_s=round(held * record_s, 1))


def order_clustering(cache, n_mc=2000, seed=1):
    blocks = []
    for b in range(1, N_BLOCKS + 1):
        p = cache / f"split_data_{b}.xlsx"
        if not p.exists():
            urllib.request.urlretrieve(f"{S3}/textdataset/split_data_{b}.xlsx", p)
        blocks.append(pd.read_excel(p).iloc[:, 1].astype(str).tolist())  # column 2 = category

    def rate(bl):
        return sum(sum(a == b for a, b in zip(l, l[1:])) for l in bl) / sum(len(l) - 1 for l in bl)

    def exact_within_block(l):  # P(two consecutive positions share a category) under a shuffle
        _, c = np.unique(l, return_counts=True)
        return float((c * (c - 1)).sum() / (len(l) * (len(l) - 1)))

    n_pairs = sum(len(l) - 1 for l in blocks)
    rng = np.random.default_rng(seed)
    mc = [rate([list(rng.permutation(l)) for l in blocks]) for _ in range(n_mc)]
    allab = sum(blocks, [])
    return dict(
        n_blocks=len(blocks), n_sentences=len(allab), n_categories=len(set(allab)),
        observed_consecutive_same=round(rate(blocks), 4),
        within_block_shuffle_exact=round(sum(exact_within_block(l) * (len(l) - 1) for l in blocks) / n_pairs, 4),
        within_block_shuffle_mc_mean=round(float(np.mean(mc)), 4),
        within_block_shuffle_mc_max=round(float(np.max(mc)), 4),
        n_mc=n_mc, seed=seed,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="chisco_textdataset", help="directory for the 45 sentence-list files")
    args = ap.parse_args()
    cache = pathlib.Path(args.cache)
    cache.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)

    order = order_clustering(cache)
    (OUT / "order_clustering.json").write_text(json.dumps(order, indent=1) + "\n")
    print(json.dumps(order, indent=1))

    rows = []
    for sub, ses, run, url in list_edfs():
        d = edf_durations(url)
        rows.append(dict(subject=sub, session=ses, run=run, **d,
                         truncated=d["records_held"] < d["records_declared"]))
    with open(OUT / "edf_truncation.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        if r["truncated"]:
            print(f"{r['subject']} run {r['run']:2d}: declared {r['declared_s']} s, held {r['held_s']} s")


if __name__ == "__main__":
    main()
