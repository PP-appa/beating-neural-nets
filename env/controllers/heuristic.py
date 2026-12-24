# Standalone subset. Native evaluation and unused imports removed.
# Copyright 2026 Garena Online Private Limited
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Evaluate rule-based policies for single-player tasks with scalar rewards."""

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable, Mapping
from copy import copy
from types import MappingProxyType

import numpy as np

Policy = Callable[[np.ndarray, int], np.ndarray]
type Action = np.ndarray | np.integer | int
type EpisodePolicy = Callable[[np.ndarray, int], Action]


class Heuristic(ABC):
    """A rule-based policy and its evaluation on the selected task."""

    task: str
    env_options: Mapping[str, object] = MappingProxyType({})

    @abstractmethod
    def __call__(self, obs: np.ndarray, step: int) -> np.ndarray:
        """Choose one action per observation at the zero-based episode step."""

    @abstractmethod
    def _outcome(self, obs: np.ndarray, reward: float, terminated: bool) -> str:
        """Classify the final transition of one episode."""


def _batch_actions(
    actors: Iterable[EpisodePolicy], obs: np.ndarray, step: int
) -> np.ndarray:
    return np.asarray([
        act(row, step) for act, row in zip(actors, obs, strict=True)
    ])


class StatefulHeuristic(Heuristic):
    """Run each episode with its own observation and action history."""

    _actors: tuple[EpisodePolicy, ...] = ()

    @abstractmethod
    def _act_one(self, obs: np.ndarray, step: int) -> Action:
        """Choose an action for one unbatched observation."""

    def _reset(self) -> None:
        """Allocate fresh mutable history for one episode."""

    def start(self) -> EpisodePolicy:
        """Keep the policy settings and start an independent player."""
        player = copy(self)
        player._actors = ()
        player._reset()
        return player._act_one

    def __call__(self, obs: np.ndarray, step: int) -> np.ndarray:
        """Drive a fixed batch. Step zero starts a fresh set of players."""
        if step == 0:
            self._actors = tuple(self.start() for _ in obs)
        return _batch_actions(self._actors, obs, step)
