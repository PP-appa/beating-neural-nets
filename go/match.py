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


def seed_panels(version, round_id):
    """Read paired game seeds for new and archived players."""
    panels = {peer: [] for peer in arena.PEERS}
    final = round_id == "final"
    source = "cold.csv.gz" if final else "development.csv.gz"
    with gzip.open(ROOT / version / source, "rt") as f:
        for row in csv.DictReader(f):
            if final:
                if row["side"] == "B":
                    panels[row["rival"]].append(int(row["seed"]))
            elif row["round"] == round_id and row["color"] == "B":
                panels[row["opponent"]].append(int(row["seed"]))
    for peer, seeds in panels.items():
        if len(seeds) != len(set(seeds)) or len(seeds) != (256 if final else 16):
            raise ValueError(f"unexpected seed panel for {peer} at {round_id}")
    return panels


def check_network(parser, network):
    if (
        not network.is_file()
        or hashlib.sha256(network.read_bytes()).hexdigest() != KATA_SHA
    ):
        parser.error("Use the original S65M network")


def play_pairs(peer, seeds, network, player, policy):
    for seed in seeds:
        command = [str(player), "--seed", str(seed), "--visits", "3072"]
        if policy is not None:
            command.extend(["--policy", str(policy)])
        commands = [command, opponent(peer, seed ^ 0x1A2B3C4D, network)]
        for side in ("B", "W"):
            row = arena.play(peer, seed, side, 0, commands, 3072)
            if row.get("error_at") == "start":
                raise RuntimeError(row["error"])
            yield row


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
    if args.peer == "kata":
        check_network(p, args.network)
    folder = ROOT / args.version / args.stage
    seeds = seed_panels(args.version, "final")[args.peer]
    policy = folder / "policy.bin" if args.stage == "selected" else None
    wins = other = 0
    for row in play_pairs(
        args.peer, seeds[: args.pairs], args.network, folder / "player", policy
    ):
        print(json.dumps(row), flush=True)
        wins += row["result"] == "win"
        other += row["result"] == "unresolved"
    print(json.dumps({"wins": wins, "games": args.pairs * 2, "unresolved": other}))


if __name__ == "__main__":
    main()
