# Adapted for standalone replay. Package imports changed.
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

"""Play single-player Atari from public screen observations."""

from controllers.atari._adventure import Adventure
from controllers.atari._air_raid import AirRaid
from controllers.atari._alien import Alien
from controllers.atari._amidar import Amidar
from controllers.atari._assault import Assault
from controllers.atari._asterix import Asterix
from controllers.atari._asteroids import Asteroids
from controllers.atari._atlantis import Atlantis, Atlantis2
from controllers.atari._backgammon import Backgammon
from controllers.atari._bank_heist import BankHeist
from controllers.atari._basketball import DoubleDunk
from controllers.atari._battle_zone import BattleZone
from controllers.atari._beam_rider import BeamRider
from controllers.atari._berzerk import Berzerk
from controllers.atari._board import TicTacToe3d
from controllers.atari._bowling import Bowling
from controllers.atari._boxing import Boxing
from controllers.atari._cards import Blackjack, Casino
from controllers.atari._cards import BreakTheBank as BreakTheBank
from controllers.atari._carnival import Carnival
from controllers.atari._centipede import Centipede
from controllers.atari._checkers import VideoCheckers
from controllers.atari._chess import VideoChess
from controllers.atari._chopper_command import ChopperCommand
from controllers.atari._clown import MrDo
from controllers.atari._controller import Atari
from controllers.atari._crazy_climber import CrazyClimber
from controllers.atari._crossbow import Crossbow
from controllers.atari._cubes import Qbert
from controllers.atari._darkchambers import Darkchambers
from controllers.atari._defender import Defender
from controllers.atari._detective import PrivateEye
from controllers.atari._discs import Trondead
from controllers.atari._diving import Seaquest
from controllers.atari._donkey_kong import DonkeyKong
from controllers.atari._earthworld import Earthworld
from controllers.atari._elevator_action import ElevatorAction
from controllers.atari._entombed import Entombed
from controllers.atari._et import Et
from controllers.atari._fishing_derby import FishingDerby
from controllers.atari._flags import FlagCapture
from controllers.atari._freeway import Freeway
from controllers.atari._frogger import Frogger
from controllers.atari._frostbite import Frostbite
from controllers.atari._golf import MiniatureGolf
from controllers.atari._gopher import Gopher
from controllers.atari._gravitar import Gravitar
from controllers.atari._gunnery import SpaceWar
from controllers.atari._haunted import HauntedHouse
from controllers.atari._hero import Hero
from controllers.atari._ice_hockey import IceHockey
from controllers.atari._invaders import SpaceInvaders
from controllers.atari._jamesbond import Jamesbond
from controllers.atari._journey import JourneyEscape
from controllers.atari._kaboom import Kaboom
from controllers.atari._kangaroo import Kangaroo
from controllers.atari._keystone_kapers import KeystoneKapers
from controllers.atari._king_kong import KingKong
from controllers.atari._klax import Klax
from controllers.atari._koolaid import Koolaid
from controllers.atari._krull import Krull
from controllers.atari._kung_fu_master import KungFuMaster
from controllers.atari._laser_gates import LaserGates
from controllers.atari._letters import Hangman, WordZapper
from controllers.atari._luggage import LostLuggage
from controllers.atari._mario_bros import MarioBros
from controllers.atari._maze import MsPacman
from controllers.atari._name_this_game import NameThisGame
from controllers.atari._numbers import BasicMath, HumanCannonball
from controllers.atari._othello import Othello
from controllers.atari._pacman import Pacman
from controllers.atari._paddle import Breakout, Pong
from controllers.atari._phoenix import Phoenix
from controllers.atari._pitfall import Pitfall, Pitfall2
from controllers.atari._pooyan import Pooyan
from controllers.atari._pyramid import MontezumaRevenge
from controllers.atari._river_raid import Riverraid
from controllers.atari._road import Enduro
from controllers.atari._road_runner import RoadRunner
from controllers.atari._robotank import Robotank
from controllers.atari._sir_lancelot import SirLancelot
from controllers.atari._skiing import Skiing
from controllers.atari._solaris import Solaris
from controllers.atari._star_gunner import StarGunner
from controllers.atari._superman import Superman
from controllers.atari._surround import Surround
from controllers.atari._tennis import Tennis
from controllers.atari._tetris import Tetris
from controllers.atari._time_pilot import TimePilot
from controllers.atari._turmoil import Turmoil
from controllers.atari._turret import DemonAttack, Galaxian
from controllers.atari._tutankham import Tutankham
from controllers.atari._up_n_down import UpNDown
from controllers.atari._venture import Venture
from controllers.atari._video_cube import VideoCube
from controllers.atari._video_pinball import VideoPinball
from controllers.atari._wizard_of_wor import WizardOfWor
from controllers.atari._yars_revenge import YarsRevenge
from controllers.atari._zaxxon import Zaxxon

GAMES: tuple[type[Atari], ...] = (
    Pong,
    Breakout,
    Enduro,
    Qbert,
    MsPacman,
    Seaquest,
    SpaceInvaders,
    MontezumaRevenge,
    BasicMath,
    Bowling,
    Hangman,
    Hero,
    HumanCannonball,
    TicTacToe3d,
    Freeway,
    Boxing,
    Surround,
    Othello,
    VideoCheckers,
    WordZapper,
    Adventure,
    FlagCapture,
    VideoCube,
    Skiing,
    SpaceWar,
    VideoChess,
    LostLuggage,
    MiniatureGolf,
    Tetris,
    Asterix,
    Atlantis,
    Atlantis2,
    Amidar,
    Carnival,
    Earthworld,
    Tennis,
    Turmoil,
    PrivateEye,
    HauntedHouse,
    DoubleDunk,
    Entombed,
    Pitfall,
    Pitfall2,
    Blackjack,
    Casino,
    JourneyEscape,
    AirRaid,
    Alien,
    KingKong,
    MrDo,
    Pooyan,
    Gravitar,
    Frogger,
    Frostbite,
    Trondead,
    WizardOfWor,
    Gopher,
    Robotank,
    VideoPinball,
    ChopperCommand,
    Assault,
    Backgammon,
    StarGunner,
    KungFuMaster,
    Defender,
    Darkchambers,
    DemonAttack,
    Asteroids,
    Galaxian,
    Phoenix,
    Koolaid,
    BeamRider,
    Berzerk,
    TimePilot,
    Tutankham,
    Centipede,
    SirLancelot,
    DonkeyKong,
    Pacman,
    Kangaroo,
    Zaxxon,
    RoadRunner,
    Crossbow,
    ElevatorAction,
    Riverraid,
    NameThisGame,
    UpNDown,
    MarioBros,
    Krull,
    LaserGates,
    Et,
    CrazyClimber,
    Solaris,
    FishingDerby,
    IceHockey,
    KeystoneKapers,
    Kaboom,
    BattleZone,
    Jamesbond,
    YarsRevenge,
    Venture,
    BankHeist,
    Klax,
    Superman,
)
