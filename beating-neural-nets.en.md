# Beating Neural Nets with Code

> [Jiayi Weng](https://trinkle23897.github.io/cv/)

Code was the first form of artificial intelligence. I think it’ll be the last, too.

![A smiling piece of code punches AlexNet and kicks Deep RL in one move.](figures/code-vs-nets.jpeg)

Six months ago, in [Learning Beyond Gradients](https://trinkle23897.github.io/learning-beyond-gradients/#en) (LBG), I [wrote this about ImageNet](https://trinkle23897.github.io/learning-beyond-gradients/#en-section-6).

> With what I know today, I cannot imagine an agent writing pure Python code, without a neural network, to solve ImageNet.

Six months later, Astra 6.3 wrote it.

It got 65.994% top-1 accuracy on ImageNet, ahead of AlexNet at 56.522% and less than four percentage points shy of ResNet-18 at 69.758%. The classifier used no neural networks (NNs) or gradient descent at any point from training through inference.

What had I measured six months ago? The limits of Heuristic Learning (HL), or the limits of the coding agents I had at the time? For that matter, do we need neural networks to build artificial general intelligence (AGI)?

My guess is that neural networks may just be a stepping stone to AGI. Once we’ve built our first AGI with neural nets, I think we can have it use Heuristic Learning to build a Heuristic AGI that doesn’t rely on neural nets at all.

Sounds a bit far-fetched. We can’t do that yet, but we can already get Astra 6.3 to write an ImageNet classifier that handily beats AlexNet without using neural nets or gradient descent.

Astra 6.2 and Astra 6.3 wrote all the code for the experiments below. I used the max setting for both.

## [Heuristic Learning](https://trinkle23897.github.io/learning-beyond-gradients/#en)

Say I asked you to write a program to play [Breakout](https://trinkle23897.github.io/learning-beyond-gradients/#en-breakout). Where would you start?

You might have the paddle chase the ball. A couple of games in, you’d notice something. The ball’s about to bounce off the wall. Why am I still chasing it? I could just work out where it’ll land and be there waiting. So you change a few lines of code and play a couple more games.

The way you decide where to move the paddle is your policy. That whole process is Heuristic Learning. With gradient descent, each update changes the weights of a neural network. With HL, someone or something intelligent looks at the feedback and edits the policy’s code directly.

## Why Neural Networks?

I sometimes think neural networks are a workaround for the scarcity of human intelligence.

Ask someone whether there’s a cat in a photo. It might take them a second. Ask them to write a program that can do the same thing, and they might spend a lifetime on it.

Neural networks are an extraordinarily economical way to use human intelligence. We collect a lot of judgments like that, write some high-level code, pick an architecture, and leave the rest to gradient descent. The idea is to get the job done with as little human intervention as possible.

But what if we lived in a parallel universe with an unlimited supply of human intelligence? I could get a million photos labeled by asking a million people for a second apiece. Or I could ask each of those million people to spend a lifetime figuring out how to write that program, each from a different angle. The first is how we train neural nets. The second is HL.

I don’t have a million research scientists at my disposal yet. But it’s pretty easy to open a few more Codex sessions. I expect the intelligence I get from Codex to grow exponentially and the cost of HL to fall just as fast. Eventually, I think we’ll be able to use HL to write a Heuristic AGI that dispenses with neural nets altogether.

## Some Evidence

Six months ago in LBG, I picked two examples to illustrate the limits of Heuristic Learning. I spent ages on Montezuma’s Revenge and topped out at 400. On ImageNet, I didn’t even know where to start. Six months later, I decided to try again.

### Beating Deep RL on Atari and MuJoCo

Getting [DQN](https://arxiv.org/abs/1312.5602) to play Atari was a landmark in AI.

Back then, I was grinding through these tasks one at a time with GPT-5.4. This time I had Astra 6.3 tackle all [104 Atari games](https://github.com/sail-sg/envpool/pull/462) and [11 MuJoCo tasks](https://github.com/sail-sg/envpool/pull/461) in [EnvPool](https://arxiv.org/abs/2206.10558) in one sweep.

In [LBG](https://trinkle23897.github.io/learning-beyond-gradients/#en-montezuma), I used Montezuma’s Revenge to illustrate the limits of heuristics. My best score back then was 400. This time I averaged 401,397. On the [57 Atari games](results/atari57.csv) I tested both times, I put today’s average up against my previous best. 53 wins, 2 ties, 2 losses.

<details markdown="1">
<summary>Atari results</summary>

| Atari | [LBG best in batch](https://trinkle23897.github.io/learning-beyond-gradients/#en-atari57) | NN mean · [Agent57](https://proceedings.mlr.press/v119/badia20a.html) | [HL mean (Astra 6.3)](https://github.com/sail-sg/envpool/pull/462#user-content-sota-scores) |
| :--- | ---: | ---: | ---: |
| Beam Rider | 4,834 | **300,509.80** | 122,030 |
| Breakout | 435 | 790.40 | **864** |
| Enduro | 138 | 2,367.71 | **2,372** |
| Pong | 21 | 20.67 | **21** |
| Q*bert | 29,525 | **580,328.14** | 63,806 |
| Seaquest | 760 | **999,997.63** | 414,839 |
| Space Invaders | 2,270 | 48,680.86 | **68,890** |
| Montezuma’s Revenge | 400 | 9,352.01 | **401,397** |

The first seven games come from the [2013 DQN paper](https://arxiv.org/pdf/1312.5602#page=6). I added the last one.

*LBG reports the best score from the batch runs, excluding the separate Breakout experiment. Agent57 scores come from the [paper’s supplement](https://proceedings.mlr.press/v119/badia20a/badia20a-supp.pdf#page=16). HL uses grayscale frames, acts every four frames and averages over 31 starts. The opening conditions and preprocessing differ across the three columns.*

On the same 31 starts, a [policy that acts on every raw RGB frame](https://github.com/sail-sg/envpool/pull/462#user-content-raw-scores) averaged 424,816 on Montezuma’s Revenge.

</details>

For each MuJoCo task, I ran the strongest neural net I had and the heuristic from the same 256 starting states. Going by mean return across the 11 tasks, the heuristics had 7 wins, 1 tie and 3 losses.

<details markdown="1">
<summary>MuJoCo results</summary>

| MuJoCo v5 | [LBG mean](https://trinkle23897.github.io/learning-beyond-gradients/#en-ant-and-halfcheetah) | NN mean | [HL mean (Astra 6.3)](https://github.com/sail-sg/envpool/pull/461) |
| :--- | ---: | ---: | ---: |
| Ant | 6,006 | [SAC](https://proceedings.mlr.press/v80/haarnoja18b.html) 5,829 | **6,573** |
| HalfCheetah | 11,837 | [TQC](https://proceedings.mlr.press/v119/kuznetsov20a.html) **17,634** | 14,720 |
| Hopper | — | [SAC](https://proceedings.mlr.press/v80/haarnoja18b.html) **4,108** | 3,794 |
| Humanoid | — | [TQC](https://proceedings.mlr.press/v119/kuznetsov20a.html) **10,370** | 9,717 |
| HumanoidStandup | — | [SAC](https://proceedings.mlr.press/v80/haarnoja18b.html) 391,702 | **393,579** |
| InvertedDoublePendulum | — | [SAC](https://proceedings.mlr.press/v80/haarnoja18b.html) 9,355.980 | **9,359.875** |
| InvertedPendulum | — | [SAC](https://proceedings.mlr.press/v80/haarnoja18b.html) 1,000 | 1,000 |
| Pusher | — | [SAC](https://proceedings.mlr.press/v80/haarnoja18b.html) −24.847 | **−24.747** |
| Reacher | — | [SAC](https://proceedings.mlr.press/v80/haarnoja18b.html) −3.297 | **−3.290** |
| Swimmer | — | [SAC](https://proceedings.mlr.press/v80/haarnoja18b.html) 316.08 | **378.99** |
| Walker2d | — | [SAC](https://proceedings.mlr.press/v80/haarnoja18b.html) 6,956 | **7,407** |

LBG reported just Ant and HalfCheetah, each averaged over five episodes with online planning. On HalfCheetah I got 11,837 back then. This time I took out the extra simulator. The policy just looks at pose and velocity. I [ran it again](results/halfcheetah.csv) from [the original five starts](https://trinkle23897.github.io/learning-beyond-gradients/#en-halfcheetah-staged-tree-mpc) and got **14,921**. The 14,720 in the table is the average over 256 episodes.

</details>

Each task has its own policy. I call all of them the same way.

```python
action = policy(obs, step)
```

The policy sees the public observation and the step count. It can keep its own history. It can’t peek inside `env`, never calls a neural network and doesn’t use a single token at runtime.

At least I’d managed to score 400 points on Montezuma’s Revenge six months ago. With ImageNet, I didn’t even know where to start.

### Beating AlexNet Without a Neural Net

So where did that 65.994% come from?

If you had to do ImageNet classification without neural nets, you could put a whole team to work figuring out how to extract features, how to represent an image, how to recognize the same object at different scales, and how to tell two very similar species apart.

I opened a fresh session with each of Astra 6.2 and Astra 6.3. Start from scratch on [ImageNet-1K](https://arxiv.org/abs/1409.0575) classification. Get top-1 accuracy as high as possible. No neural networks, pretrained features, or gradient descent anywhere in the submitted program, from training through inference.

I hadn’t suggested an algorithm. To my surprise, both agents independently came back with Fisher vectors.

Everybody remembers that [AlexNet](https://proceedings.neurips.cc/paper_files/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html) won ImageNet in 2012. What did the runner-up use?

I [looked it up](https://arxiv.org/pdf/1409.0575#page=18). ISI, the runner-up in classification, used [Fisher vectors](https://link.springer.com/article/10.1007/s11263-013-0636-x) too.

ISI trained its linear classifiers with a [passive-aggressive algorithm](https://www.jmlr.org/papers/v7/crammer06a.html). Both versions of Astra went with [ridge regression](https://homepages.math.uic.edu/~lreyzin/papers/ridge.pdf).

The 65.994% I mentioned at the start came from a separate experiment. I took an earlier program Astra 6.3 had written and ran two rounds of selection. Each round, I opened four fresh sessions and had each one revise the same code. Whichever version got the highest top-1 on 16,000 development images went into the next round. I retrained the winner on the full training set and scored it on the official validation set.

#### What does Astra 6.3’s ImageNet policy look like?

The inference code 6.3 wrote comes to 237 lines of Python. How does it recognize a Persian cat?

It resizes the photo to nine different scales, works out colors and edge directions from the pixels, then measures how the patches differ from 992 common patterns learned from the training set. That turns a photo into 239,072 numbers, or one Fisher vector.

A weighted sum of those numbers gives us the Persian cat score. Where do the weights come from? Give every Persian cat in the training set a 1 and everything else a 0. With ridge regression we can solve for the weights of all 1,000 classes at once. I’ve simplified both snippets below.

```python
# X holds features, Y labels
# D sets the penalty
W = solve(X.T @ X + D, X.T @ Y)
scores = x @ W  # new photo x
```

We could take the top five and call it a day. But 6.3 came up with a neat heuristic for double-checking the top 25.

Say Persian cat makes the top 25. If I cover up its score, can you still tell it’s a Persian cat just by looking at the scores of 512 other classes?

Which 512? Take all the Persian cats in the training set and see which other classes score highest on average.

```python
# S holds training image scores
other = {}
for c in range(1000):
    mask = Y[:, c] == 1
    avg = S[mask].mean(0)
    avg[c] = -float("inf")
    _, other[c] = avg.topk(512)
```

I dumped the row for Persian cat. The first four entries were Angora rabbit, Pomeranian, Pekingese and hamster. I had to get to number five to find a cat.

So if the picture looks a lot like a rabbit, should the Persian cat score go up or down?

Suppose real Persian cats tend to score high on both rabbit and Pomeranian, while false alarms tend to score high on rabbit alone. Next time both scores are high, give Persian cat a boost. If only rabbit scores high, lower the Persian cat score.

The program uses all 512 scores together to decide whether the pattern looks more like a real Persian cat or a past false alarm. After adjusting the top 25, it picks the top five out of all 1,000 classes.

6.3 wrote the code for double-checking a prediction. The program learned from ImageNet that it helps to check for rabbits when you’re trying to spot a Persian cat.

![Patches from nine scales of a cat photo form a Fisher vector. Ridge scores 1,000 classes. Each of the top 25 gets a second look using 512 related scores, then the top five come from all 1,000 classes.](figures/imagenet-policy.webp)

| ImageNet-1K | Top-1 | Top-5 | Weights (MiB) | H200 single-image p95 (ms) |
| :--- | ---: | ---: | ---: | ---: |
| [AlexNet](https://proceedings.neurips.cc/paper_files/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html) · [TorchVision](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.alexnet.html) | 56.522% | 79.066% | 233.09 | 17.38 |
| HL (Astra 6.2) | 59.296% | 79.454% | 62.28 | 21.54 |
| HL (Astra 6.3) | 65.994% | 83.896% | 62.18 | 20.77 |
| [ResNet-18](https://arxiv.org/abs/1512.03385) · [TorchVision](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet18.html) | 69.758% | 89.078% | 44.66 | 20.98 |

Both HL policies beat AlexNet on both top-1 and top-5.

*AlexNet and ResNet-18 accuracies are from TorchVision. I measured latency one image at a time over all 50,000 validation images, from a decoded RGB image to the top five predictions back on the CPU.*

Could Fisher + ridge be a trick that only works on ImageNet? I tried another version of 6.3’s code against convolutional neural networks (CNNs) on four more vision tasks. Both sides trained from scratch on the same data.

| Task | Metric | Fisher + ridge | CNN |
| :--- | :--- | ---: | ---: |
| [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) · Clothing classification | Accuracy ↑ | 93.61% | 94.77% |
| [Omniglot](https://github.com/brendenlake/omniglot) · One-shot character recognition (20-way) | Accuracy ↑ | 90.00% | 93.25% |
| [CamVid](https://mi.eng.cam.ac.uk/research/projects/VideoRec/CamVid/) · Street segmentation (unseen video) | mIoU ↑ | 45.1 | 55.2 |
| [NYU Depth V2](https://cs.nyu.edu/~fergus/datasets/nyu_depth_v2.html) · Monocular depth | Mean per-image RMSE (m) ↓ | 0.83 | 0.71 |

Six months ago, I put “I cannot imagine” in writing. This time I’ll make a prediction you can hold me to.

Replace Astra 6.3 with the next generation and start from scratch again. My bet is that the resulting policy will beat TorchVision’s ResNet-18 at 69.758% top-1 on ImageNet-1K, still without neural networks or gradient descent. I think it’ll beat neural nets on other vision tasks too.

### Beating the Teacher at Go in 2,000 Lines

[AlphaGo](https://www.nature.com/articles/nature16961) was a landmark in AI.

I had Astra 6.3 play 32 games of 19×19 Go against a decent Go engine, [Pachi 500](https://pachi.or.cz/). Every turn I sent it the board and asked for a coordinate. Six wins, 26 losses.

What if I had it write a program from scratch to play in its place? Even worse. The first version won just one game in 512 against the same Pachi.

In [AlphaGo Zero](https://www.nature.com/articles/nature24270), the neural net has two jobs. The policy tells Monte Carlo tree search (MCTS) which moves to explore first. The value estimates how likely the player is to win from the current position. The program plays itself using MCTS, then trains the network on the search results at each move and the eventual outcome of the game.

What if we kept MCTS and self-play, took out just the neural net, and tried HL?

The player 6.3 wrote scores moves with tables of local patterns and decision trees. To judge the position, it quickly plays out continuations for both sides and counts the area each controls. It remembers what it took all that searching to figure out. The next time, it’s a reflex.

Say the program keeps giving a move a low score in a certain shape. Every time it actually reads out the position, though, it likes the move. So it uses its self-play records to bump up the score. The move it had to think so hard to find last time is now the first one it considers.

The player trains exclusively on its own games, without a neural net or gradient descent. What does 6.3, the author of the player, get to see?

After each iteration I have the program play 32 games apiece against three opponents. All 6.3 gets back from the outside world is three numbers, one win rate per opponent. It never sees the moves from any of those 96 games. It takes those three numbers, goes back to its self-play records, and edits the code.

I gave Astra 6.2 the same prompt. Both ran for [300 iterations](results/go.csv). The blue and orange lines show how often the programs written by 6.3 and 6.2 beat Pachi. The dashed purple line is Astra 6.3 playing directly.

![Win rate against Pachi 500 over 300 iterations of 19×19 self-play. Astra 6.3 playing directly won 6/32 games (18.75%).](figures/go19-pachi.png)

The 6.3 program played 36,000 games against itself. I picked the version to keep, switched 6.3 off, and played another 512 games against Pachi. This time the program won 384. That’s 75%.

Including MCTS, the player is about 2,000 lines of C++. What it learned from self-play fits in a 34.9 MiB file. It stores move scores for different shapes, how to answer the previous move, and trees and tables for estimating who will own each point.

How about the other opponents? Once the selections were final, I tested the first and selected versions of both players independently, 512 games per matchup. Each cell shows the win rate (wins/games).

| 19×19 player | Pachi 500 | [GNU Go](https://www.gnu.org/software/gnugo/) 10 | [KataGo](https://github.com/lightvector/KataGo) S65M (1 visit) |
| :--- | ---: | ---: | ---: |
| Astra 6.2 · Initial | 0% (0/512) | 0% (0/512) | 0% (0/512) |
| Astra 6.2 · Selected | 15.6% (80/512) | 15.8% (81/512) | 0.6% (3/512) |
| Astra 6.3 · Initial | 0.2% (1/512) | 0.6% (3/512) | 0.2% (1/512) |
| Astra 6.3 · Selected | **75.0%** (384/512) | **54.5%** (279/512) | **12.5%** (64/512) |

I bet that with the next model running HL from scratch, we’ll get a player with much higher win rates against all three opponents in fewer than 300 iterations, maybe even a 5,000 Elo player.

## Some Thoughts

I went back to [LBG](https://trinkle23897.github.io/learning-beyond-gradients/#en-section-6) and read the sentence right before the one I quoted at the top of this post.

> It is bounded by what code can express, especially in complex perception and long-horizon generalization.

Come to think of it, how did I get from “I can’t imagine a coding agent writing this” to “code can’t express this”?

As far as I can tell, Python hasn’t gotten any more expressive in the last six months.

On Atari and MuJoCo, when the environment was simple enough and the agent writing the policy made good use of the feedback, we could sometimes get to a perfect score in an hour just by iterating on the code.

ImageNet suggests that as the agents writing the code get smarter, we can start to solve problems I’d thought would be really hard to tackle with heuristics.

Go was more interesting. When I spent Astra 6.3’s tokens on picking moves, it won 18.75% of its games against Pachi. When I spent them on improving a Go policy, I ended up with a program that won 75% of its games against Pachi and didn’t need a single token to play.

So how far can Heuristic Learning go?

### Heuristic AGI

Back to that parallel universe.

If I really had a million research scientists at my disposal, why would I stop at getting a computer to recognize cats?

Could I just ask them to figure out how to build AGI?

People in that universe could spend as much intelligence as they wanted searching the discrete space of programs, testing, modifying, and combining different ways to solve a problem.

I think there’s a good chance people in that universe would build an enormous expert system from scratch and get to AGI without using a single neural network. Let’s call it Heuristic AGI.

### Rethinking Neural Networks and LLMs

Suppose we could implement an AGI entirely in code. Looking back from there, how would we explain why neural networks and LLMs work?

For starters, what’s a model?

Take the Go player. I put its model size at 34.9 MiB. Suppose I take the score for a particular shape out of that file and hardcode it in C++. Did I just make the model smaller? What if I turn all the decision trees into if-else statements?

By that reasoning, the code is part of the model too.

Take a CNN. It learns the weights of its filters. But who decided to look at one small patch at a time and use the same set of filters everywhere in the image?

We did. If I’ve learned to spot a cat’s ear in the top left corner of a photo, why should I have to learn it all over again in the bottom right? So we built that assumption right into the architecture.

Turns out we’ve been handcrafting heuristics all along. We just call it inductive bias.

If we think of an AGI as a program that knows all the rules, we can take another look at what we’re doing in machine learning today.

- Pretraining extracts rules from a mountain of data and sees how many we can cram into a neural net.
- Architecture search looks for a way to represent those rules that makes them easier to learn from data and lets us fit more of them into a network of the same size.
- Scaling laws describe how loss varies with model size, data, and compute. My intuition is that a bigger network can hold more rules.
- RL finds useful rules by trial and error and writes them into the policy.
- Distillation teaches a smaller model the rules a larger model learned. If the smaller model’s architecture can’t express some of those rules, there’s an error you can’t train away.

We can take this a step further and look at prompts, skills, and model weights the same way.

Say I catch Codex doing something wrong during a rollout. I tell it what to do the next time it runs into the same situation. Next time it gets it right.

I could put that instruction in every prompt, have Codex write it into AGENTS.md, or use the data from that interaction for a round of RL fine-tuning. In all three cases I’ve added a rule to the system. What changes is where the rule lives and how it gets executed.

If you follow this line of reasoning, RL as a Service makes little sense for a mature AGI. It should be able to work out the rules it needs from the context I give it for a particular task. If I give the network the same information and it still needs RL fine-tuning to figure out what to do, I’d say it still has some rules left to learn. It’s some way off AGI.

### Robotics

Six months ago, I suggested in [LBG](https://trinkle23897.github.io/learning-beyond-gradients/#en-section-6) that a robot could accumulate experience through hierarchical HL, then periodically train that experience back into a neural network.

Thinking about it now, if I already have a piece of code that solves the problem perfectly well, why would I go train a neural net to approximate it?

The robot could use HL to write a policy on the fly. If it runs into the same problem again, it can reuse the solution. It’s a cache that saves intelligence.

We could write code with HL to solve all 11 MuJoCo tasks above. As frontier models get smarter, a controller that takes an hour to write today might take a minute. A generation later, it might take a second to write a better one.

Suppose that works. A robot sees a flight of stairs with uneven steps. In the ten seconds it takes to walk over, it writes a policy and tries it a few times in a simulator. When it first saw the stairs, it didn’t know how to climb them. By the time it gets there, it does. Next time it sees a similar staircase, it can just reuse the policy.

Seen this way, a reflex might just be a cache for intelligence.

### Are we approaching RSI the right way?

By [recursive self-improvement (RSI)](https://www.sciencedirect.com/science/article/pii/S0065245808604180), I mean AI finding better architectures and algorithms to improve itself.

Suppose we’ve built the first generation of AGI and we ask it to do the research to build the second. Will the second generation still be a neural network?

One big problem I have with neural nets is how long it takes to try something. You find a problem, collect data, run experiments, see if your idea works, then scale it up to a frontier model. Some ideas take a whole new pretraining run just to test.

With a Heuristic AGI, in principle I could look at the code that handles the problem, fix the part that’s wrong, and run a regression test. Sometimes that whole iteration might take a few seconds. That process itself could be a form of continual learning.

Of course, we might stick with neural nets all the way. Start with a simple [Transformer](https://arxiv.org/abs/1706.03762) and keep doing architecture search. The architecture gets more complex and more efficient at extracting rules from data. Maybe the architecture itself eventually encodes so many rules that the thing works at random initialization, with no training at all. Haven’t we just built one enormous heuristic by hand?

Back to Go. Astra 6.3 used HL to write a Go policy from scratch. While it was at it, it also wrote the algorithm that lets the policy learn from its own games.

The way 6.3 looks at the results of an experiment, figures out what went wrong, and decides how to change the code for the next iteration is itself a policy. Could we use HL to write that policy too? Could we then have it improve itself?

![A coding agent waters a tree that grows code. Can the code pick up a watering can and grow the next tree?](figures/code-grows-code.webp)

Earlier, when I was trying to work out whether Heuristic AGI was feasible, I imagined a parallel universe with an unlimited supply of human intelligence. It occurred to me later that if we actually train a neural net to the point of AGI, the number of copies I can put to work on research at the same time will pretty much depend on how much compute I have. With enough compute, I’d have a pretty good approximation of that parallel universe.

So why not have the first neural AGI build us a Heuristic AGI from scratch? If that works, we can use code to improve code from then on.

If the best way to build AGI today is with neural networks, could that be because we don’t have AGI yet?

## Reproducing the experiments

[Download the code, weights and results](https://trinkle23897.github.io/beating-neural-nets/reproduce.html#en). You can check the ImageNet scores and replay all 6,144 Go games on a laptop.

## Disclaimer

These are my personal views. They do not represent my employer’s position. This article is unrelated to any specific company project, product plan, or internal work.

## Acknowledgments

Many of the ideas here grew out of everyday conversations with [Siping Wang](https://github.com/wangsiping97). Thank you, Siping.

Thanks to [Chenyang Zhao](https://zhaochenyang20.github.io/Chayenne/), [Tairan He](https://tairanhe.com/), and [Cheng Lu](https://luchengthu.github.io/) for the feedback.

## Citation

To cite this post in LaTeX, you can use the following BibTeX entry.

```bibtex
@misc{weng2026beating_neural_networks_with_code,
  title = {{Beating Neural Nets with Code}},
  author = {Weng, Jiayi},
  year = {2026},
  month = dec,
  howpublished = {\url{https://trinkle23897.github.io/beating-neural-nets/}},
  note = {Blog post}
}
```
