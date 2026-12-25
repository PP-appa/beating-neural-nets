# Reproducing the experiments

Start with the data for [Atari](results/atari57.csv), [MuJoCo](results/mujoco11.csv), [four more vision tasks](cv/scores.csv) and [Go](results/go.csv). Individual ImageNet predictions and Go game records are linked below.

## Get the code and weights

The [repository](https://github.com/Trinkle23897/beating-neural-nets) uses [Git LFS](https://git-lfs.com/) for weights, prediction arrays and self-play training data. Install Git and Git LFS first. Access is required while the repository is private.

~~~sh
git lfs install
git clone https://github.com/Trinkle23897/beating-neural-nets.git
cd beating-neural-nets
git lfs pull
~~~

To check just the reported numbers, prefix the clone command with `GIT_LFS_SKIP_SMUDGE=1` and skip the last line. Run `git lfs pull` later when you need the models.

Run the commands below from the repository root. Use Linux, Bash and Python 3.12 with separate environments for each experiment. Supply your own datasets, game ROMs and third-party engines.

## Check the results on a laptop

The first two commands use only the Python standard library. The second checks the legality of the moves and independently scores completed games. Install NumPy and Matplotlib to redraw the plots.

~~~sh
python3 verify.py
python3 go/replay.py
python3 -m pip install numpy matplotlib
python3 figures/plot.py
~~~

The verifier counts comparisons in the [Atari 57](results/atari57.csv) and [MuJoCo 11](results/mujoco11.csv) tables, recomputes ImageNet accuracy and latency per image, reads the four CV tasks from their summary, and checks every point and denominator in the [Go results](results/go.csv). Pull the LFS files to verify all four CV tasks directly from the predictions. The plot script writes two figures to `runs/`.

## Atari and MuJoCo

The 104 Atari policies come from [EnvPool `9082c3fa`](https://github.com/sail-sg/envpool/tree/9082c3fa0759a98c2d3d8f827ded43cf5db721f9/envpool/atari) and the 11 MuJoCo policies from [`a78dbefd`](https://github.com/sail-sg/envpool/tree/a78dbefd5c27e16eb0770503a84575d4ad21094b/examples/heuristic). The standalone copy adapts imports and the evaluation interface. Each policy can remember its own history and receives only the public observation and step count at runtime.

### Atari

~~~sh
python3 -m pip install numpy==2.2.6 gymnasium==1.2.3 ale-py==0.11.2 opencv-python-headless==4.12.0.88
python3 env/atari.py Breakout --noops 0
python3 env/atari.py DoubleDunk
python3 env/atari.py all57
~~~

Make the corresponding games available to ALE. The zero-wait Breakout opening scores 864. Double Dunk averages about 23.4 across 31 starts. The discrete controller waits 0 through 30 frames with no automatic FIRE and no sticky actions. It takes one action every four frames given four 84 × 84 grayscale frames. The 108,000-frame cap includes the opening wait. LBG reported the best score in the batch run. Agent57 scores come from the [paper supplement](https://proceedings.mlr.press/v119/badia20a/badia20a-supp.pdf#page=16). The opening and preprocessing protocols differ across sources.

The [57-game table](results/atari57.csv) uses the discrete joystick means in the NOOP openings column of [PR #462](https://github.com/sail-sg/envpool/pull/462#user-content-sota-scores). The PR lists [the revision used for each score](https://github.com/sail-sg/envpool/pull/462#user-content-score-versions). Some openings were also used during tuning. Some policies drew on [walkthroughs or emulator internals](https://github.com/sail-sg/envpool/blob/9082c3fa0759a98c2d3d8f827ded43cf5db721f9/examples/heuristic/atari_sources.md) during development.

Run `python3 env/atari.py MontezumaRevenge` for the grayscale policy (mean 401,397). Add `--raw` for the policy that acts on every original RGB frame (mean 449,429).

I replayed all 31 starts for three policies on macOS arm64 with the bundled code and the dependencies above. The [individual returns](results/atari_replay.csv) average 81,227 for grayscale Q*bert and 449,429 for frame-by-frame RGB Montezuma’s Revenge, both matching the PR. Grayscale Seaquest averaged 566,518 here and 632,103 in the PR. I haven’t pinned down why. Run `python3 env/atari.py Seaquest` to compare each opening.

### MuJoCo

Use the same environment for the [five HalfCheetah starts](results/halfcheetah.csv).

~~~sh
python3 -m pip install mujoco==3.6.0
python3 env/halfcheetah.py
~~~

On seeds 100–104, with a maximum of 1,000 steps, the original controller without planning averages 4,785.30 and the new one averages 14,921.29. The 11,837 quoted in the article came from [LBG with online planning](https://trinkle23897.github.io/learning-beyond-gradients/#en-halfcheetah-staged-tree-mpc).

For the 11-task table, use a separate environment with Linux x86-64, MuJoCo 3.11.0 and default EnvPool v5 settings. Install the prerequisites from the [pinned build instructions](https://github.com/sail-sg/envpool/blob/a78dbefd5c27e16eb0770503a84575d4ad21094b/docs/content/build.rst). Build and install the wheel.

~~~sh
git clone https://github.com/sail-sg/envpool.git
git -C envpool checkout --detach a78dbefd5c27e16eb0770503a84575d4ad21094b
make -C envpool bazel-release
python3 -m pip install envpool/dist/*.whl
python3 env/mujoco_eval.py Walker2d-v5
python3 -m pip install stable-baselines3 sb3-contrib huggingface-hub
python3 env/mujoco_eval.py all11 --nn
~~~

Each comparison covers seeds 60,040,000 through 60,040,255, including failures. The optional `--nn` flag downloads the pinned [Minari checkpoints](results/mujoco11.csv) and evaluates deterministic actions. The HumanoidStandup neural policy uses the first 45 observation entries. Trajectories can vary across simulator builds.

## ImageNet

Download the per-image labels, ranks and latencies for [Astra 6.2](vision/6.2/evaluation/valid.csv.gz) and [Astra 6.3](vision/6.3/evaluation/valid.csv.gz), the [class mapping](vision/6.3/evaluation/classes.csv) or the [TorchVision timings](results/torchvision.csv.gz).

Both full fits used all 1,281,167 training images and seed 0. During development, 1,245,167 images were used for fitting, 16,000 for selection and 20,000 reserved until the full fit. The 6.3 run started from an earlier implementation and selected one of four candidates in each of two rounds. The 6.2 release includes the fix for memory use. Development weights are under `training/choice/`. Use `model/` for the final results.

### Inference and timing

Use CUDA-enabled PyTorch, Triton, NumPy and Pillow. Reference versions include Python 3.12, CUDA 13, PyTorch 2.11, NumPy 2.3.5 and Pillow 12. Install matching TorchVision for the neural baselines. Supply one photo or put the 50,000 original validation JPEGs under `val/`, preserving filenames and bytes.

~~~sh
python3 vision/evaluate.py 6.3 photo.jpg
python3 vision/evaluate.py 6.3 val --save predictions63.csv
python3 vision/evaluate.py 6.2 val --save predictions62.csv
python3 vision/evaluate.py alexnet val
python3 vision/evaluate.py resnet18 val
~~~

The zero-based class IDs follow sorted WNIDs in each model’s `evaluation/classes.csv`. The separate ImageNetV2 Matched Frequency predictions are excluded from the article’s 50,000-image validation scores. The 6.3 model gets 32,997 images right at Top-1 and 41,948 at Top-5.

Weight sizes count deployed parameter files in MiB, with 1,048,576 bytes per MiB. P95 was measured on H200 after warmup, one image at a time. The timer starts with decoded RGB on CPU and stops after the top five predictions return to CPU, including preprocessing and synchronization. Latency depends on the hardware and software stack. The article uses TorchVision’s V1 accuracy for AlexNet and ResNet-18 and measured latencies for both.

### Refit from the training images

Arrange [ImageNet-1K](https://www.image-net.org/challenges/LSVRC/2012/) as `train/n01440764/n01440764_10026.JPEG` and so on. Choose one of the commands below and a new output directory. The fitting code uses two visible CUDA devices. Allow several hundred GB for image shards and intermediate features.

~~~sh
bash vision/refit.sh 6.3 train work63
bash vision/refit.sh 6.2 train work62
~~~

The packer checks every JPEG’s SHA-256 and writes 1,000 images per shard in the original order. The refit re-extracts features with the selected dictionaries, fits the classifier and quantizes it. It does not repeat model selection. Each recipe is in `training/freeze.md`. To evaluate new weights, run `python3 vision/evaluate.py 6.3 val --weights work63/submission` or substitute 6.2 and its output folder. Byte-level checks on some caches can fail across numerical libraries or hardware.

### Four more vision tasks

[All scores](cv/scores.csv) come from a separate 6.3 implementation written from scratch. Each task gets a new dictionary and classifier. Only NumPy is needed to check the archived predictions.

~~~sh
python3 -m pip install numpy
python3 cv/verify.py
~~~

Fashion-MNIST uses 10,000 test images. Omniglot uses 20 episodes of 20-way one-shot recognition. Both methods can use labels for the background alphabets. CamVid uses 171 frames from Seq05VD, a video unseen in training. NYU Depth V2 uses 654 test images, filled depth, the Eigen crop and the mean of per-image RMSE.

For training, place the archive files specified in `cv/sources.json` under `datasets/`. That file lists the URLs and checksums. Install PyTorch, NumPy and OpenCV. Choose the relevant lines below and use a fresh copy for each new run. Dense prediction can use hundreds of GB of scratch space. Predictions and training code are included. CNN checkpoints are not included.

~~~sh
export TASK_DATA="$PWD/datasets"
bash cv/train.sh fashion
bash cv/train.sh omni
bash cv/train.sh camvid
bash cv/train.sh nyu
~~~

## 19×19 Go

Use C++17, Make and Python 3.12. Build the players, ask the selected 6.3 player for a GTP move and generate a self-play game. The short self-play example caps search at 64 visits for a quick test.

~~~sh
make -C go -j4
printf 'genmove B\nstats\nquit\n' | go/6.3/selected/player --policy go/6.3/selected/policy.bin --seed 789692860 --visits 3072
go/6.3/selected/player --policy go/6.3/selected/policy.bin --selfplay 1 --seed 17 --visits 64 > game.txt
~~~

`start/` is the initial player and `selected/` is the chosen player. The 6.2 selection is iteration 127. The 6.3 selection is the version at iteration 300, first seen at 227. The held-out row labeled 300 marks the end of selection. Each `lineage.csv` identifies code and weights by SHA-256. The source revisions are in `revisions.tar.xz`. Ready-to-play configurations cover the initial and selected players.

### Play against the external engines

| Game records | Initial | Selected |
| :--- | :--- | :--- |
| Astra 6.2 | [1,536 games](go/6.2/cold.csv.gz) | [1,536 games](go/6.2/endpoint.csv.gz) |
| Astra 6.3 | [1,536 games](go/6.3/cold.csv.gz) | [1,536 games](go/6.3/endpoint.csv.gz) |

Each development round used 32 games against each opponent. The coding agent received only the three win rates. Faint lines show individual rounds. Solid lines average up to ten recent rounds, with the initial player plotted separately. Diamonds show 512 new games. The separate 6/32 direct-play result is available as an aggregate.

Install the desired engine on PATH. Use [Pachi](https://pachi.or.cz/) 12.90 without DCNN and with its data files, [GNU Go](https://www.gnu.org/software/gnugo/) 3.8, or [KataGo](https://github.com/lightvector/KataGo) 1.18.1 with [S65M](https://media.katagotraining.org/uploaded/networks/models/kata1/kata1-b6c96-s65341184-d9428755.txt.gz) and `go/kata.cfg`. Reference hashes are in `go/opponents.sha256`. Each pair swaps colors.

~~~sh
python3 go/match.py 6.3 selected pachi
python3 go/match.py 6.2 start gnu
python3 go/match.py 6.3 selected kata --network kata1-b6c96-s65341184-d9428755.txt.gz
python3 go/match.py 6.3 selected pachi --pairs 256 > matches.jsonl
~~~

The board is 19×19 with 7.5 komi, area scoring, positional superko and no suicide. Two consecutive passes end a game, with a limit of 1,536 plies. Each player has at most 3,072 visits per move against Pachi 500, GNU Go level 10 or KataGo at one visit. Each matchup uses 256 seeds, once per color. Unfinished games and disagreements about the winner stay in the denominator and count as zero wins. Engine builds and floating-point differences can change fresh games.

### Repeat the last fitted update

Install xz and compile the Go code first. These commands refit from 4,290 and 13,312 self-play games respectively and compare the output bytes with the selected weights. Use a 64-bit little-endian system, preferably Linux x86-64 and GCC.

~~~sh
bash go/refit.sh 6.3 policy63.bin
bash go/refit.sh 6.2 policy62.bin
~~~

Each refit starts from the weights immediately before that update. It does not repeat the coding and selection decisions across all 300 rounds. To check the win rates alone, run `python3 go/replay.py`.
