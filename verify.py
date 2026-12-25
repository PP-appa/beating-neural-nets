"""Reconstruct the article's main results with only the Python standard library."""

import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, quantiles

ROOT = Path(__file__).resolve().parent


def rows(path):
    path = ROOT / path
    with gzip.open(path, "rt") if path.suffix == ".gz" else path.open() as file:
        yield from csv.DictReader(file)


def environment():
    for file, a, b, column, expected in [
        (
            "atari57",
            "heuristic_noop_mean",
            "lbg_native_best",
            "heuristic_vs_lbg",
            (53, 2, 2),
        ),
        ("mujoco11", "heuristic_mean_256", "nn_mean_256", "heuristic_vs_nn", (7, 1, 3)),
    ]:
        counts = Counter()
        for row in rows(f"results/{file}.csv"):
            diff = float(row[a]) - float(row[b])
            result = "higher" if diff > 0 else "lower" if diff < 0 else "equal"
            assert result == row[column], row
            counts[result] += 1
        assert (counts["higher"], counts["equal"], counts["lower"]) == expected
        print(file, dict(counts))
    replay = list(rows("results/atari_replay.csv"))
    assert [int(r["opening_noops"]) for r in replay] == list(range(31))
    for key, expected in [
        ("Qbert_gray", 81227),
        ("Seaquest_gray", 566518),
        ("MontezumaRevenge_raw", 449429),
    ]:
        score = mean(int(r[key]) for r in replay)
        assert round(score) == expected, (key, score)
        print(key, "31 starts", f"{score:,.2f}")
    hc = list(rows("results/halfcheetah.csv"))
    assert [int(d["seed"]) for d in hc] == list(range(100, 105))
    print(
        "HalfCheetah, five starts",
        f"{mean(float(r['envpool_a78dbefd']) for r in hc):,.2f}",
    )


def p95(times):
    return quantiles(times, n=100, method="inclusive")[94]


def vision():
    tv = {r["image"]: r for r in rows("results/torchvision.csv.gz")}
    assert len(tv) == 50000
    for name, value in [("alexnet", 17.38), ("resnet18", 20.98)]:
        latency = p95([float(row[name + "_ms"]) for row in tv.values()])
        assert round(latency, 2) == value
        print(name, f"{latency:.2f} ms p95")
    reference = {}
    for version, expected in [
        ("6.2", (29648, 39727, 21.54)),
        ("6.3", (32997, 41948, 20.77)),
    ]:
        folder = ROOT / "vision" / version / "evaluation"
        classes = {int(r["class_id"]): r["wnid"] for r in rows(folder / "classes.csv")}
        assert len(classes) == len(set(classes.values())) == 1000
        for split, n in [("valid", 50000), ("v2", 10000)]:
            inputs, times = {}, []
            top1 = top5 = 0
            for r in rows(folder / (split + ".csv.gz")):
                y = int(r["true_class"])
                pred = [int(r[f"pred{i}"]) for i in range(1, 6)]
                assert len(set(pred)) == 5 and set(pred) <= classes.keys()
                inputs[r["filename"]] = (r["sha256"], classes[y])
                top1 += y == pred[0]
                top5 += y in pred
                times.append(int(r["latency_ns"]) / 1e6)
            assert len(times) == len(inputs) == n and min(times) > 0
            assert reference.setdefault(split, inputs) == inputs
            latency = p95(times)
            if split == "valid":
                assert inputs.keys() == tv.keys()
                assert (top1, top5, round(latency, 2)) == expected
            print(
                "ImageNet" if split == "valid" else "ImageNetV2",
                version,
                f"{top1}/{n} ({100 * top1 / n:.3f}%) top-1, {top5}/{n} ({100 * top5 / n:.3f}%) top-5, {latency:.2f} ms p95",
            )
    cv = json.loads((ROOT / "cv/results/all.json").read_bytes())
    for name, group, metric, model, digits, expected in [
        ("fashion", None, "accuracy", "whole_hard", 2, (93.61, 94.77)),
        ("omni", None, "accuracy", "whole_supervised", 2, (90, 93.25)),
        ("camvid", "Seq05VD", "miou", "local", 1, (45.1, 55.2, 47.1)),
        ("nyu", "all", "rmse", "oriented", 2, (0.83, 0.71, 0.72)),
    ]:
        result = cv[name][group] if group else cv[name]
        methods = [model, "cnn"] + (["cnn_grid"] if group else [])
        values = tuple(round(result["methods"][k][metric], digits) for k in methods)
        assert values == expected
        print(name, result["n"], metric, dict(zip(methods, values)))


def go():
    summary = {}
    peers = {"Pachi 500": "pachi", "GNU Go 10": "gnu", "KataGo S65M": "kata"}
    for r in rows("results/go.csv"):
        key = (
            r["author"].split()[-1],
            r["evaluation"],
            int(r["round"]),
            peers[r["opponent"]],
        )
        assert key not in summary
        summary[key] = int(r["wins"]), int(r["games"])
    assert len(summary) == 1818
    for version, selected in [("6.2", 127), ("6.3", 300)]:
        d = ROOT / "go" / version
        lineage = list(rows(d / "lineage.csv"))
        assert [int(r["round"]) for r in lineage] == list(range(301))
        dev = defaultdict(list)
        dev_seeds = set()
        for r in rows(d / "development.csv.gz"):
            dev[int(r["round"]), r["opponent"]].append(int(r["wins"]))
            dev_seeds.add(r["seed"])
        assert len(dev) == 903
        for (i, peer), wins in dev.items():
            assert (
                (sum(wins), len(wins))
                == (int(lineage[i][peer]), 32)
                == summary[version, "development", i, peer]
            )
        starts = set()
        for stage, i in [("cold", 0), ("endpoint", 300)]:
            archive = list(rows(d / (stage + ".csv.gz")))
            panel = {(r["rival"], r["seed"], r["side"]) for r in archive}
            assert len(panel) == len(archive) == 1536
            assert all(
                (p, seed, "BW"[side == "B"]) in panel and seed not in dev_seeds
                for p, seed, side in panel
            )
            if i == 0:
                starts = panel
            assert starts == panel
            for peer in peers.values():
                results = Counter(r["result"] for r in archive if r["rival"] == peer)
                assert (results["win"], sum(results.values())) == summary[
                    version, "held_out", i, peer
                ]
                print(
                    "Go",
                    version,
                    stage,
                    peer,
                    f"{results['win']}/512",
                    f"{results['win'] / 512:.1%}",
                )
        for sub, filename, column, i in [
            ("start", "solution.h", "source_sha256", 0),
            ("selected", "solution.h", "source_sha256", selected),
            ("selected", "policy.bin", "weights_sha256", selected),
        ]:
            file = d / sub / filename
            content = file.read_bytes()
            expected = lineage[i][column]
            if content.startswith(b"version https://git-lfs.github.com/spec/v1"):
                assert f"oid sha256:{expected}" in content.decode().splitlines()
            else:
                assert hashlib.sha256(content).hexdigest() == expected


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so checks are enabled")
    environment()
    vision()
    go()
