"""Score individual Atari games on the 31 starts used in the article."""

import argparse
import csv
from itertools import count
from pathlib import Path
from statistics import mean

import ale_py
import gymnasium as gym
from gymnasium import wrappers

from controllers.atari.heuristic import GAMES

gym.register_envs(ale_py)
LIMIT = 108_000
IDS = {
    name.lower(): name
    for name in gym.registry
    if name.startswith("ALE/") or name.endswith("NoFrameskip-v4")
}
TASKS = {cls.task[:-3].lower(): cls for cls in GAMES}


class Opening(gym.Wrapper):
    """Count the wait, any points from it, and the ROM's own reset frames."""

    def reset(self, **kwargs):
        obs, info = super().reset(**kwargs)
        self.points = 0.0
        for _ in range(self.noops):
            obs, reward, end, cap, info = self.step(0)
            self.points += reward
            if end or cap:
                raise ValueError("Game ended during the opening")
        return obs, info

    def step(self, action):
        obs, reward, end, cap, info = self.env.step(action)
        return obs, reward, end, cap or info["episode_frame_number"] >= LIMIT, info


def score(game, noops):
    player = TASKS[game.lower()]()
    choose = player.start()
    with gym.make(
        IDS.get(game.lower() + "noframeskip-v4", IDS["ale/" + player.task.lower()]),
        frameskip=1,
        repeat_action_probability=0.0,
        max_num_frames_per_episode=0,
        max_episode_steps=-1,
        full_action_space=True,
        **{k: v for k, v in player.env_options.items() if k in ("mode", "difficulty")},
    ) as env:
        names = env.unwrapped.get_action_meanings()
        buttons = [names.index(ale_py.Action(b).name) for b in player.actions]
        opening = Opening(env)
        opening.noops = noops
        stack = wrappers.FrameStackObservation(
            wrappers.AtariPreprocessing(opening, noop_max=0), 4
        )
        obs, _ = stack.reset(seed=784201)
        total = opening.points
        for step in count():
            obs, reward, end, cap, _ = stack.step(buttons[choose(obs, step)])
            total += reward
            if end or cap:
                return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", help="e.g. Breakout, Pong, or all57")
    parser.add_argument("--noops", type=int, choices=range(31), help="one opening only")
    args = parser.parse_args()
    games = [args.game]
    if args.game == "all57":
        with (Path(__file__).resolve().parents[1] / "results/atari57.csv").open() as f:
            games = [row["game"] for row in csv.DictReader(f)]
    starts = range(31) if args.noops is None else [args.noops]
    for game in games:
        if game.lower() not in TASKS:
            parser.error(f"Unknown game {game}")
        scores = []
        for start in starts:
            scores.append(score(game, start))
            print(game, start, scores[-1], flush=True)
        print(game, "mean", mean(scores), flush=True)


if __name__ == "__main__":
    main()
