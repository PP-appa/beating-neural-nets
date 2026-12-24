"""Play a fresh paired match with the seeds and rules of the held-out panel."""

import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

import arena

ROOT = Path(__file__).resolve().parent
KATA_SHA = "c99f9f4ce544bcf9f742b6a73ca4112a8507681782873f555227bd0469eec0e6"


def opponent(peer, seed, model):
    if peer == "pachi":
        return [
            "pachi",
            "--nodcnn",
            "--rules",
            "chinese",
            "--seed",
            str(seed),
            "-t",
            "=500",
            "-d",
            "0",
            "threads=1",
            "resign_threshold=0",
            "pass_all_alive=1",
        ]
    if peer == "gnu":
        return [
            "gnugo",
            "--mode",
            "gtp",
            "--quiet",
            "--level",
            "10",
            "--seed",
            str(seed),
            "--chinese-rules",
            "--positional-superko",
            "--never-resign",
            "--capture-all-dead",
            "--play-out-aftermath",
        ]
    return [
        "katago",
        "gtp",
        "-config",
        str(ROOT / "kata.cfg"),
        "-model",
        str(model),
        "-override-config",
        f"nnRandSeed={seed},searchRandSeed={seed}",
    ]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("version", choices=["6.2", "6.3"])
    p.add_argument("stage", choices=["start", "selected"])
    p.add_argument("peer", choices=arena.PEERS)
    p.add_argument("--pairs", type=int, default=1)
    p.add_argument("--network", type=Path, default=Path(arena.NET))
    args = p.parse_args()
    if not 1 <= args.pairs <= 256:
        p.error("Choose 1 to 256 pairs")
    if (
        args.peer == "kata"
        and hashlib.sha256(args.network.read_bytes()).hexdigest() != KATA_SHA
    ):
        p.error("Use the original S65M network")
    folder = ROOT / args.version / args.stage
    with gzip.open(folder.parent / "cold.csv.gz", "rt") as f:
        seeds = [
            int(row["seed"])
            for row in csv.DictReader(f)
            if row["side"] == "B" and row["rival"] == args.peer
        ]
    assert len(set(seeds)) == len(seeds) == 256
    wins = other = 0
    for seed in seeds[: args.pairs]:
        player = [str(folder / "player"), "--seed", str(seed), "--visits", "3072"]
        if args.stage == "selected":
            player.extend(["--policy", str(folder / "policy.bin")])
        commands = [player, opponent(args.peer, seed ^ 0x1A2B3C4D, args.network)]
        for side in ("B", "W"):
            row = arena.play(args.peer, seed, side, 0, commands, 3072)
            if row.get("error_at") == "start":
                raise RuntimeError(row["error"])
            print(json.dumps(row), flush=True)
            wins += row["result"] == "win"
            other += row["result"] == "unresolved"
    print(json.dumps(dict(wins=wins, games=args.pairs * 2, unresolved=other)))


if __name__ == "__main__":
    main()
