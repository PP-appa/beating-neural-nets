# Beating Neural Networks with Code

> [Jiayi Weng](https://trinkle23897.github.io/cv/)

Code 是人工智能最早的形式，而人工智能也终将回归到 code。

![笑眯眯的 code 拳打 AlexNet，脚踢 Deep RL。](figures/code-vs-nets.jpeg)

在半年前写的 [Learning Beyond Gradients](https://trinkle23897.github.io/learning-beyond-gradients/)（LBG）里，我把 coding agent 看实验结果、改代码、再跑实验的过程叫做 Heuristic Learning（HL）。当时我用这套方法，纯靠代码就解决了 Atari 和 MuJoCo 里的几个任务。

那么，Heuristic Learning 的上限在哪里？能不能用它做更复杂的事情？未来，我们有没有可能不用神经网络（NN），仅靠代码就实现通用人工智能（AGI）？

这次，我想看看 coding agent 写出来的代码能在多大程度上替代神经网络。做完实验，我发现不用 NN 和梯度下降，也能做到下面几件事：

- 在一些机器人和游戏任务上，打败或追平经典的深度强化学习（Deep RL）算法；
- 在 ImageNet 上完爆 AlexNet；
- 让围棋程序靠自弈不断进步，面对同一个对手，胜率比写出它的 LLM 还高。

本文的实验代码均由 Astra 6.2 和 Astra 6.3 生成，两个模型都用的是 max 档。

## Heuristic Learning

比如让你写个程序玩[打砖块](https://github.com/Trinkle23897/learning-beyond-gradients/blob/a583487b1ec2f7cf99f20e83876c3c5c41fc6fb2/learning-beyond-gradient.md?plain=1#L255-L261)，你会怎么写？

一个简单的策略是先让挡板追着球跑。然后玩两把发现不对：球都撞墙弹回来了，为啥还追它？不如算算它会落在哪儿，提前过去等着。于是改了几行代码，又玩了两把。

接球的办法就是 policy，整个过程就叫 Heuristic Learning（HL）。用梯度下降训练一个 policy，每一步更新的是神经网络的权重。用 HL 训练一个 policy，一次更新就是由任何形式的智能提供反馈，把 policy 本身的代码直接改了。

## Some Evidence

### Beating Deep RL on Atari and MuJoCo

用 [DQN](https://arxiv.org/abs/1312.5602) 玩 Atari 游戏是一项划时代的工作。

半年前，我用 GPT-5.4 做这些任务，还得一个个费劲地啃。现在，我直接让 Astra 6.3 把 [EnvPool](https://arxiv.org/abs/2206.10558) 里的 [104 款 Atari 游戏](https://github.com/sail-sg/envpool/tree/6f31905b4a781fb223c17b8419d888c30effacb5/envpool/atari)和 [11 个 MuJoCo 任务](https://github.com/sail-sg/envpool/pull/461)都平推了一遍。

我在 [LBG](https://github.com/Trinkle23897/learning-beyond-gradients/blob/a583487b1ec2f7cf99f20e83876c3c5c41fc6fb2/learning-beyond-gradient.md?plain=1#L463-L475) 里专门拿 Montezuma’s Revenge 来讲 heuristic 的局限。当时最高打了 400 分。**这次换了 31 种开局，平均打了 401,397 分。**

只看两次都测过的 [57 款 Atari 游戏](results/atari57.csv)，拿今天的平均分去打半年前的最高分，**53 胜，2 平，2 负。**

<details markdown="1">
<summary>Atari 实验结果</summary>

| Atari | [LBG 批量最高分](https://github.com/Trinkle23897/learning-beyond-gradients/blob/a583487b1ec2f7cf99f20e83876c3c5c41fc6fb2/atari/atari57/atari57_env_mode_summary.csv) | NN 均分 · [Agent57](https://proceedings.mlr.press/v119/badia20a.html) | [HL 均分（Astra 6.3）](https://github.com/sail-sg/envpool/pull/462#user-content-sota-scores) |
| :--- | ---: | ---: | ---: |
| Beam Rider | 4,834 | **300,509.80** | 122,030 |
| Breakout | 435 | 790.40 | **864** |
| Enduro | 138 | 2,367.71 | **2,372** |
| Pong | 21 | 20.67 | **21** |
| Q*bert | 29,525 | **580,328.14** | 63,806 |
| Seaquest | 760 | **999,997.63** | 414,839 |
| Space Invaders | 2,270 | 48,680.86 | **68,890** |
| Montezuma’s Revenge | 400 | 9,352.01 | **401,397** |

前 7 款是 [2013 年那篇 DQN 论文](https://arxiv.org/pdf/1312.5602#page=6)选的。最后一款是我加的。

*LBG 取批量实验最高分，不含单独调试打砖块的成绩。Agent57 取自[论文附录](https://proceedings.mlr.press/v119/badia20a/badia20a-supp.pdf#page=16)。HL 用灰度图，每 4 帧做一次决策，取 31 种开局的均分。三组实验的开局和预处理有差异。*

同样是这 31 种开局，如果让 policy [看原始 RGB 画面，每帧做一次决策](https://github.com/sail-sg/envpool/pull/462#user-content-raw-scores)，Montezuma’s Revenge 的均分能到 424,816。

</details>

到了 MuJoCo，我把[公开的 NN checkpoint](https://github.com/sail-sg/envpool/blob/a78dbefd5c27e16eb0770503a84575d4ad21094b/examples/heuristic/README.md#L137-L165) 下载下来，让 NN 和 heuristic 从相同的 256 个起点各跑一遍。按平均回报算，11 个任务里，heuristic **7 胜，1 平，3 负。**

<details markdown="1">
<summary>MuJoCo 实验结果</summary>

| MuJoCo v5 | [LBG 均分](https://github.com/Trinkle23897/learning-beyond-gradients/blob/a583487b1ec2f7cf99f20e83876c3c5c41fc6fb2/learning-beyond-gradient.md?plain=1#L623-L653) | NN 均分 | [HL 均分（Astra 6.3）](https://github.com/sail-sg/envpool/pull/461) |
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

LBG 只报过 Ant 和 HalfCheetah，都是带在线规划的 5 局均分。HalfCheetah 当时是 11,837 分。这次拿掉额外的模拟器，只看姿态和速度，回到 [LBG 的 5 个起点](https://github.com/Trinkle23897/learning-beyond-gradients/blob/a583487b1ec2f7cf99f20e83876c3c5c41fc6fb2/learning-beyond-gradient.md?plain=1#L642-L653)上[单独复测](results/halfcheetah.csv)，均分 **14,921**。表里的 14,720 是 256 局的均分。

</details>

每个任务都有自己的 policy，调用起来都是同一行。

```python
action = policy(obs, step)
```

policy 只看公开的观测和当前步数，可以自己记历史。它读不到 `env` 的内部状态，不调用 NN，运行时连一个 token 都不用。

我开始怀疑，半年前我测到的究竟是 heuristic 的上限，还是 GPT-5.4 写 heuristic 的上限？

### Beating AlexNet on ImageNet without a Neural Network

[AlexNet](https://proceedings.neurips.cc/paper_files/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html) 是一项划时代的工作。

我在 [LBG](https://github.com/Trinkle23897/learning-beyond-gradients/blob/a583487b1ec2f7cf99f20e83876c3c5c41fc6fb2/learning-beyond-gradient.md?plain=1#L163) 里拿 ImageNet 举过反例。

> 比如在我目前认知范围内，我想不出有个 agent 能搓出一个纯 Python code、不用神经网络去解决 ImageNet。

这次我给 Astra 6.2 和 Astra 6.3 各开了个新会话，让它们从零做 [ImageNet-1K](https://arxiv.org/abs/1409.0575) 分类，Top-1 越高越好。交出来的程序从训练到推理都**不用 NN、预训练特征或梯度下降**。

我没指定算法。两边各自做了一遍，居然都选了 **[Fisher Vector](https://link.springer.com/article/10.1007/s11263-013-0636-x) + [ridge regression](https://homepages.math.uic.edu/~lreyzin/papers/ridge.pdf)** 这条路。

下表里 6.3 的成绩来自另一组实验。我拿它早先写的代码做了两轮四选一，每轮开 4 个新会话，各改一版。哪版在 16,000 张开发图上的 Top-1 最高，下一轮就接着改哪版。最后用全部训练图重新训练，再测官方验证集。

6.3 最后写出来的 policy 是怎么认图的？它把一张照片缩放到 9 个尺寸，统计各个图块和常见图案的差异，合成一个 Fisher Vector。训练时，ridge 用这些向量和类别标签，直接解线性方程，学出给 1,000 个类别打分的权重。

认图时，程序先给 1,000 个类别打分，再把前 25 名拎出来复查。对每个候选，它会看另外 512 个相关类别的分数。这组分数更像过去猜对的时候，还是把别的东西错认成它的时候？根据这个判断调完分，再从全部类别里选出前 5 名。

![同一只猫，缩放到 9 个尺寸。图块的差异汇成 Fisher Vector，ridge 给 1,000 个类别打分。前 25 名各参考 512 个相关类别的分数复查，调分后再从全部 1,000 类里选前 5 名。](figures/imagenet-policy.webp)

大家都记得 2012 年 ImageNet 的冠军是 AlexNet。那年的第二名用的是什么？

我翻了下[比赛记录](https://arxiv.org/pdf/1409.0575#page=18)，分类亚军 ISI 也用了 Fisher Vector。他们当时用 [Passive-Aggressive 算法](https://www.jmlr.org/papers/v7/crammer06a.html)训练线性分类器，这次两版 Astra 都用了 ridge。

| ImageNet-1K | Top-1 | Top-5 | 权重文件（MiB） | H200 单图 P95（ms） |
| :--- | ---: | ---: | ---: | ---: |
| [AlexNet](https://proceedings.neurips.cc/paper_files/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html) · [TorchVision](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.alexnet.html) | 56.522% | 79.066% | 233.09 | 17.38 |
| HL（Astra 6.2） | 59.296% | 79.454% | 62.28 | 21.54 |
| HL（Astra 6.3） | 65.994% | 83.896% | 62.18 | 20.77 |
| [ResNet-18](https://arxiv.org/abs/1512.03385) · [TorchVision](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet18.html) | 69.758% | 89.078% | 44.66 | 20.98 |

表里两版 HL policy 的 Top-1 和 Top-5 都超过了 AlexNet。

*AlexNet 和 ResNet-18 的准确率取自 TorchVision。单图延迟在 5 万张验证图上逐张实测，从输入已解码的 RGB 图像算到 CPU 拿到前 5 个预测结果。*

这套 Fisher + ridge 会不会只在 ImageNet 上 work？我拿 6.3 写的另一版代码和卷积神经网络（CNN）比了 4 个 CV 任务。两边用同一批数据，都从零开始训。

| 任务 | 指标 | Fisher + ridge | CNN |
| :--- | :--- | ---: | ---: |
| [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) · 服饰分类 | 准确率 ↑ | 93.61% | 94.77% |
| [Omniglot](https://github.com/brendenlake/omniglot) · 单样本识字（20 选 1） | 准确率 ↑ | 90.00% | 93.25% |
| [CamVid](https://mi.eng.cam.ac.uk/research/projects/VideoRec/CamVid/) · 街景分割（未见视频） | mIoU ↑ | 45.1 | 55.2（同网格 47.1） |
| [NYU Depth V2](https://cs.nyu.edu/~fergus/datasets/nyu_depth_v2.html) · 单目深度估计 | 逐图 RMSE 均值（米）↓ | 0.83 | 0.71（同网格 0.72） |

*「同网格」指把 CNN 的输出降采样到和 Fisher + ridge 一样的 12 × 16 网格上再评分。*

半年前我在 LBG 里留了句「我想不出」。这次干脆留个可以被打脸的预测。

把 Astra 6.3 换成下一代模型，照样从零开始。我猜最后留下的 policy 依然不用 NN、不用梯度下降，ImageNet-1K 的 Top-1 就能超过 TorchVision 版 ResNet-18 的 69.758%。

### Beating an LLM’s Win Rate at Go with 2,000 Lines of C++

[AlphaGo](https://www.nature.com/articles/nature16961) 是一项划时代的工作。

我让 Astra 6.3 跟一个还算可以的围棋 AI [Pachi 500](https://pachi.or.cz/) 下了 32 盘十九路围棋。每一手都把棋盘发给它，让它回一个坐标。6 胜 26 负。

那让它从零写个程序替自己下呢？更惨。第一版跟同一档 Pachi 下了 512 盘，只赢了 1 盘。

[AlphaGo Zero](https://www.nature.com/articles/nature24270) 里，NN 负责两件事。policy 告诉蒙特卡洛树搜索（MCTS）优先算哪几手，value 估计当前局面有多大胜算。棋手在 MCTS 的指导下跟自己下棋，再拿每一步的搜索结果和最后的输赢训练 NN。

如果把 MCTS 和 self-play 都留下，单把 NN 拿掉，换成 HL 呢？

6.3 写的棋手用棋形统计表和决策树给落点打分。想知道局面好不好，就快速模拟双方接下来怎么走，再数子估分。它把搜索时好不容易算出来的结论记下来，变成下次的条件反射。

比如，碰到某种棋形，程序一开始总给某一手打低分，仔细一算却又总觉得这手棋值得下。程序就根据这些自弈记录调高它的分数。上次想了半天才找到的好棋，成了下次的第一反应。

棋手只用自弈棋谱训练，全程不用 NN 和梯度下降。那写棋手的 6.3 能看到什么？

每轮结束，我让棋手跟三个对手各下 32 盘。**6.3 能拿到的外部反馈只有三个数，分别是对这三个对手的胜率。** 这 96 盘棋的棋谱，它一盘都看不到。它拿着这三个数，回去看自弈棋谱、改代码。

我给 Astra 6.2 也发了同一份 prompt。两边各跑 [300 轮](results/go.csv)。蓝线和橙线分别是 6.3 和 6.2 写的棋手对 Pachi 的胜率，紫红色虚线是 Astra 6.3 裸下的胜率。

![Win rate against Pachi 500 over 300 iterations of 19×19 self-play. Astra 6.3 playing directly won 6/32 games (18.75%).](figures/go19-pachi.png)

6.3 这边一共下了 36,000 盘自弈。选好版本，关掉 6.3，再跟 Pachi 下 512 盘。**这次赢了 384 盘，胜率 75%。**

连 MCTS 算在内，棋手的代码一共约 2,000 行 C++。自弈学到的东西存在一份 34.9 MiB 的文件里，包括不同棋形下各个落点的分数、怎么应对上一手的统计，以及用来判断每块地最后归谁的决策树和统计表。

换个对手呢？选好版本后，我把两边的首版和终版都拿去独立测试，跟三个对手各下 512 盘。表里是胜率（胜局数/总局数）。

| 十九路棋手 | Pachi 500 | [GNU Go](https://www.gnu.org/software/gnugo/) 10 | [KataGo](https://github.com/lightvector/KataGo) S65M（1 visit） |
| :--- | ---: | ---: | ---: |
| Astra 6.2 · 首版 | 0%（0/512） | 0%（0/512） | 0%（0/512） |
| Astra 6.2 · 终版 | 15.6%（80/512） | 15.8%（81/512） | 0.6%（3/512） |
| Astra 6.3 · 首版 | 0.2%（1/512） | 0.6%（3/512） | 0.2%（1/512） |
| Astra 6.3 · 终版 | **75.0%**（384/512） | **54.5%**（279/512） | **12.5%**（64/512） |

## Some Thoughts

Atari 和 MuJoCo 的实验告诉我们，如果 env 足够简单，外部智能提供的反馈足够有效，我们甚至可以在一个小时内用代码迭代出一个拿满分的 policy。

ImageNet 的实验告诉我们，看起来最难用 heuristic 做的任务，居然也能做。外部智能越强，越能从反馈里看出下一步该改哪里，写出来的 policy 也就有机会变得更强。

围棋实验告诉我们，在一个具体任务上，迭代出来的 policy 可以比写出它的 AI 还强。

那么，Heuristic Learning 的下一步是什么？神经网络和梯度下降真的是 AGI 的必要条件吗？

### Heuristic AGI

LLM 可能是人类智力稀缺条件下的 workaround。

让一个人判断一张照片里有没有猫，可能只需要一秒钟。让他把自己怎么认出猫的写成程序，可能够他研究一辈子。

神经网络提供了一种非常经济地使用人类智力的方式。人类提供大量判断，写一些粗粒度的代码，定好网络结构。梯度下降负责找出能复现这些判断的规则。

但假如我们生活在一个拥有无限人类智力的平行宇宙呢？我们是不是完全可以尝试另一条技术路线，投入大量智能，直接在程序构成的离散空间里搜索、验证、修改、组合各种解决问题的方法，手搓出一个 AGI？

这个平行宇宙离我们有多远？上面三个实验里，负责看实验结果、改代码的，已经是 AI 了。

我想再往前走一步。既然可以用 HL 手搓一个下围棋的 policy，能不能把「看实验结果、决定下一轮怎么改代码」这个 policy 也手搓出来？

![coding agent 浇出一棵长代码的树。树上长出来的 code，能不能也拿起水壶，浇出下一棵树？](figures/code-grows-code.webp)

假如这条路能一直走下去，有朝一日我们真有了一个 Heuristic AGI，我觉得它有几个很好的性质。

- **可解释性**。可以逐行审查代码，看它在干啥、为什么这么写。
- **持续学习（continual learning）**。有时改几行代码就能修好一个特定问题，再用回归测试检查其他行为有没有被改坏。
- **迭代速度快**。哪里有问题就改哪里，不用每次都重新跑一遍预训练和后训练的 pipeline。

### Rethinking Neural Networks and LLMs

假设 AGI 可以用纯代码实现，我们再回过头来看，NN 和 LLM 为什么能 work？

我们可以先把这个 AGI 理解为一个掌握了所有规则（rules）的程序。

从这个角度看，神经网络相当于事先给规则定好了形态，再用梯度下降去拟合这些规则。当然，可能拟合得不太好。通常我们在训练时固定网络结构，用梯度下降调整连续的参数。HL 还可以改程序本身的结构，直接在离散空间里搜索。

- 预训练（pretraining）相当于从海量数据中抽取规则，往 NN 里塞，看看能塞进去多少。
- 架构搜索（architecture search）相当于给这些规则找一个合适的形态，让同一个网络能容纳更多的规则。
- Scaling laws 描述的是模型规模、数据量、计算量和 loss 之间的关系。我的直觉是，NN 越大，能容纳的规则就越多。
- 强化学习（RL）相当于在试错中找到一些很有用的规则，再把它们写进 policy 里。
- 蒸馏（distillation）相当于把大模型学到的规则教给小模型。如果有些规则小模型怎么也表达不出来，那就有一部分误差怎么训也消不掉。

在这个意义上，prompt、skills 和模型权重其实是统一的，都能改变底层规则的执行条件和顺序。给定一段 context，相当于把无限多种情况缩小到一个有限的范围，再用已有的规则从中挑出最有可能的结果。

再说个暴论。按这个思路推下去，RL as a Service 是个伪命题。一个成熟的 AGI 理论上只需要修改 prompt、skills 之类的东西就能完成任务，完全不需要为每个新任务单独做 RL fine-tuning。如果两者做不到同样的效果，我会觉得这个 NN 的那套规则还没学到位，离 AGI 还有距离。

### 当前的 RSI 路线是正确的吗？

当我们有了第一版 AGI 之后，如果叫它生成下一版 AGI，我想它也许不会用神经网络。因为 NN 版的 AGI 迭代起来太慢了，往往要经过预训练、后训练等环节才能投入使用。改一条 heuristic，有时几秒钟就能迭代一轮。

我理解的[递归自我改进（recursive self-improvement，RSI）](https://www.sciencedirect.com/science/article/pii/S0065245808604180)，就是让 AI 自己发现更合适的结构和算法，改进自己。

如果最终目的是找到一个合适的结构，能涵盖这些规则，那为什么不直接从数据里抽取、压缩规则，一步步搭出一个 AGI？为什么还要预先定义好网络结构，再把抽出来的规则硬塞进去，看看合不合适？

为什么还在用适合人类迭代的方式构建 AGI？为什么还需要用 NN 绕一圈？

当然，还有一条可能的路径。从一个很简单的 [Transformer](https://arxiv.org/abs/1706.03762) 开始，不断做架构搜索。结构越来越复杂，从数据里提取规则的速度也越来越快。说不定到最后，光是结构本身就包含了足够多的规则，连训练都省了，随机初始化就能 work。这不也相当于手搓了一个巨大的 Heuristic AGI 吗？

### Robotics

半年前我在 [LBG](https://github.com/Trinkle23897/learning-beyond-gradients/blob/a583487b1ec2f7cf99f20e83876c3c5c41fc6fb2/learning-beyond-gradient.md?plain=1#L165-L180) 里设想，机器人可以先用 hierarchical HL 积累经验，再定期把这些经验训回 NN 里。

现在来看，有一个更直接的解法。机器人可以用 HL 动态生成代码策略来解决问题。如果下次遇到相同的问题，就复用之前的解法，相当于有了一个 cache，可以节约智能。

前面 11 个 MuJoCo 任务，都可以用 HL 生成代码直接解决。我相信，随着前沿模型的智能水平提升，今天要花一个小时才能写出来的控制策略，以后可能只需要一分钟。再下一代，可能只需要一秒钟就能生成一个更好的控制策略。

如果上述情况可以实现，那么遇到一个新的场景，比如一段台阶高低不一的楼梯，机器人可以在走过去的十秒钟里写好一个 policy，再在模拟器里试几遍。刚看见这段楼梯的时候还不会上，走到跟前就会了。下次遇到类似的楼梯，直接复用这个 policy 就行了。

从这个角度来看，条件反射可能就是智能的 cache。

## 实验复现

[代码、权重、实验记录和复现步骤](https://trinkle23897.github.io/beating-neural-nets/reproduce.html#zh)都在这里。用一台普通笔记本就能核对 ImageNet 的分数，也能把围棋的 6,144 盘测试棋逐盘回放一遍。

## 免责声明

本文仅代表个人观点，不代表公司立场。文中讨论与任何公司具体项目、产品规划或内部工作无关。

## 致谢

感谢 [Siping Wang](https://github.com/wangsiping97)，本文的很多灵感都来自我们平时的讨论。

感谢 [Tairan He](https://tairanhe.com/) 的反馈。

## 引用

如果需要在 LaTeX 里引用这篇文章，可以用下面的 BibTeX。

```bibtex
@misc{weng2026beating_neural_networks_with_code,
  title = {{Beating Neural Networks with Code}},
  author = {Weng, Jiayi},
  year = {2026},
  month = dec,
  howpublished = {\url{https://trinkle23897.github.io/beating-neural-nets/}},
  note = {Blog post}
}
```
