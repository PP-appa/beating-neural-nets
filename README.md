# Beating Neural Nets with Code

[English](https://trinkle23897.github.io/beating-neural-nets/#en) · [中文](https://trinkle23897.github.io/beating-neural-nets/#zh) · [Reproduction guide](REPRODUCE.md) · [实验复现](REPRODUCE.zh.md) · [ImageNet and Go prompts and skills](https://trinkle23897.github.io/beating-neural-nets/reproduce.html#en-prompts) · [Prompt 和 skill](https://trinkle23897.github.io/beating-neural-nets/reproduce.html#zh-prompts)

Can a coding agent build a policy that beats it at Go? What about an ImageNet classifier without neural networks? These are the programs, trained policies and measurements behind Jiayi Weng’s follow-up to [Learning Beyond Gradients](https://trinkle23897.github.io/learning-beyond-gradients/).

Open [the article](index.html) and [the guide](reproduce.html) locally, or run these checks with Python 3.12. They need only the standard library and the recorded results.

~~~sh
python3 verify.py
python3 go/replay.py
~~~

| Experiment | What to inspect |
| --- | --- |
| [Atari and MuJoCo](https://trinkle23897.github.io/beating-neural-nets/reproduce.html#en-control) | [57 Atari comparisons](results/atari57.csv), [episode scores and seeds](results/atari-openings.csv), [11 paired comparisons](results/mujoco11.csv) and [five HalfCheetah starts](results/halfcheetah.csv) |
| [ImageNet](https://trinkle23897.github.io/beating-neural-nets/reproduce.html#en-imagenet) | [`imagenet/`](imagenet/) contains both classifiers, training recipes, label maps, per-image ranks and latency. |
| [Beyond ImageNet](https://trinkle23897.github.io/beating-neural-nets/reproduce.html#en-beyond-imagenet) | [`beyond-imagenet/`](beyond-imagenet/) compares the code policy with CNNs trained from scratch on classification, one-shot recognition, segmentation and depth prediction. |
| [19×19 Go](https://trinkle23897.github.io/beating-neural-nets/reproduce.html#en-go) | [Development and held-out results](results/go.csv), selected C++ players, weights and records for the last fitted updates |

The scores are archived observations. Each guide distinguishes recounting the measurements, running a fixed policy, and fitting it again. The repository excludes third-party datasets, ROMs and opponent executables. The adapted EnvPool controllers retain their [Apache 2.0 license](https://github.com/sail-sg/envpool/blob/a78dbefd5c27e16eb0770503a84575d4ad21094b/LICENSE).

## Updating the article

The source repository uses [Git LFS](https://git-lfs.com/) for weights, prediction arrays and compressed self-play data. Run `git lfs install` before cloning, or `git lfs pull` inside an existing checkout. Readers who just want to check the figures can skip the large downloads. See the [guide](REPRODUCE.md).

In the source repository, edit [English](beating-neural-nets.en.md) and [中文](beating-neural-nets.md) together. Keep corresponding sections in the same order. To regenerate the two offline HTML files from Markdown, use Python 3.12.

~~~sh
python3 -m pip install -r requirements.txt
python3 build.py
~~~

The local `site/template.html` comes from the blog's `uv run build.py --article-template` command. It embeds the layout, language switcher and counter so this repository builds independently. Only the published site records visits. Each page shares its count across languages, and the guide has a separate count.

The deployment workflow verifies the results and builds the public site in an empty `_site/` directory with `python3 build.py --publish`. The public files are the two pages, their media, the linked results and the prompts, skills and task instructions listed in `build.py`.
