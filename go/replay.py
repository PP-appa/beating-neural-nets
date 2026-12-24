"""Replay the archived games. No engines, network access or weights required."""

import csv
import gzip
from collections import Counter
from pathlib import Path

from arena import judge
from referee import Board, KOMI

ROOT = Path(__file__).resolve().parent


def recount(path):
    tally = Counter()
    with gzip.open(path, "rt") as f:
        for row in csv.DictReader(f):
            board = Board()
            for move in map(int, row["moves"].split()):
                board.play(move)
            if row["agreement"] == "unfinished":
                assert row["result"] == "unresolved" and not row["diff"]
            else:
                b, w = board.area()
                diff = b - w - KOMI
                assert diff == float(row["diff"])
                results = [
                    ("B+" if x > 0 else "W+") + str(abs(x))
                    for x in (diff, float(row["peer_diff"]))
                ]
                scored = judge(dict(side=row["side"], scores=results), board)
                assert scored["agreement"] == row["agreement"]
                assert scored["result"] == row["result"]
            tally[row["rival"], row["result"]] += 1
    for peer in ("pachi", "gnu", "kata"):
        w, loss, other = [tally[peer, r] for r in ("win", "loss", "unresolved")]
        assert w + loss + other == 512
        print(path.parent.name, path.name, peer, f"{w}/512 wins, {other} unresolved")


if __name__ == "__main__":
    for version in ("6.2", "6.3"):
        for stage in ("cold", "endpoint"):
            recount(ROOT / version / f"{stage}.csv.gz")
