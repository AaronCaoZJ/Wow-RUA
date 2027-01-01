# Reinforcement Learning in Robotics: A Survey

- **作者与机构**:Jens Kober、J. Andrew Bagnell、Jan Peters;Bielefeld University CoR-Lab 与 Honda Research Institute Europe(Kober),Carnegie Mellon University Robotics Institute(Bagnell),Max Planck Institute for Intelligent Systems 与 TU Darmstadt(Peters)
- **时间**:2013 年;The International Journal of Robotics Research
- **链接**:[DOI](https://doi.org/10.1177/0278364913495721) · 未收录 PDF(出版社版权)
- **规模**:作者版 38 页(正文约 31 页),正文约 2.5 万词(含 5 张文献表),引用约 220 篇;被引 4,655(OpenAlex,2027-01-01)
- **类型**:综述

## 一句话

写给 RL 和机器人两个社区的真机 RL 综述。核心写法是「先命名难点,再按『靠什么让问题变得可解』分三章,最后用一个 ball-in-a-cup 案例把前面各章的手段在同一任务上串一遍」。

## 全文结构

| 部分 | 做什么 | 篇幅 |
| --- | --- | --- |
| 1 Introduction | 用乒乓球机器人定义状态、动作、策略、奖励;1.1–1.3 把 RL 分别放进机器学习、最优控制、机器人学里定位;说明两类读者和章节路线 | 约 11% |
| 2 A Concise Introduction to RL | MDP、三种回报定义、价值函数法与策略搜索、二者对比、函数逼近;Table 1–2 | 约 26% |
| 3 Challenges in Robot RL | 四个「curse」:维度、真机样本、欠建模与模型不确定、目标设定 | 约 10% |
| 4 Tractability Through Representation | 状态动作离散化、价值函数逼近、预结构化策略;Table 3 | 约 16% |
| 5 Tractability Through Prior Knowledge | 示教、任务结构化、用先验引导探索;Table 4 | 约 10% |
| 6 Tractability Through Models | mental rehearsal 的核心问题、配合前向模型的学习方法;Table 5 | 约 8% |
| 7 A Case Study: Ball-in-a-Cup | 一个任务分 7 个小节走完:任务与奖励、策略表示、示教、策略搜索、仿真、真机结果、价值函数替代方案 | 约 13% |
| 8 Discussion | 开放问题、实践难点、给 RL 社区的经验 | 约 6% |

## 分类原则

主轴是「让问题变得可解的关键手段」。引言原话:"grouping them based on the key insights employed to make the Robot Reinforcement Learning problem tractable";第 4 节开头把手段收成三条:"effective representations, approximate models, and prior knowledge or information",对应第 4、5、6 节。归类是多标签的:一篇工作用了几种手段,就出现在几张表里,例如 Bagnell and Schneider (2001) 同时列在 Table 2、3、5。

算法轴单独放在第 2 节:价值函数法与策略搜索、基于模型与无模型,摘要说这两组选择是全文重点。Table 1 把价值函数法分成 model-based / model-free,Table 2 把策略搜索分成 gradient / other。算法轴只在背景里交代一次,第 4–6 节只按手段组织。

## 章节写法

- 第 3 节的四个难点共用一个 ball-paddling 例子(Figure 3)算出具体量:状态 2 × (7 + 3) = 20 维,动作 7 维;每维离散成 10 级时 n 维状态有 10^n 个;机器人控制频率 500 Hz–3 kHz。每个难点末尾指向后文给出对策的章节,如 3.2 指向第 6 节。
- 第 4–6 节开头一段讲原则并指向本节的表,各小节再用加粗段首小标题分条,例如 4.3 有 7 条(Via Points & Splines、Motor Primitives 等)。每条先用一两句说思路和适用条件,再列真机任务和引用,写任务名,不展开算法。
- 每节挑一个成功系统配照片讲关键技巧,如 Figure 4 的 Brainstormers 把吸收态的值固定为 0,防止神经网络价值函数发散。
- 用数字支撑判断,如 cart-pole "less than 20 seconds of interaction"、导航任务 "20 minutes";作者常用 "in our experience" 交代亲手经验。

## 图表的用法

共 8 张图、5 张表。

- Figure 1:四个机器人照片,图注逐个写出所用方法类别(价值函数、无模型策略梯度、基于模型的策略搜索、前向模型),同时展示覆盖面和分类。
- Figure 2:用「奖励结构复杂度 × 交互/序列复杂度」两轴摆放监督学习、模仿学习、contextual bandit、RL 等问题,给 RL 这个问题本身定位,不是给其他综述定位。
- Figure 3、8:贯穿例子。ball-paddling 服务第 3 节,ball-in-a-cup 服务第 7 节。Figure 8 是三联图:动作示意、kinesthetic teach-in、学到的最终动作,图注写明约 75 次 PoWER 迭代后球能稳定入杯。
- Table 1–5:统一两列「Approach | Employed by...」,只列引用,不列任务或结果,作用是文献索引。

## 引言与定位

开头用乒乓球例子把 s、a、π、R 落到球的位置速度、关节力矩等物理量上,再用三个小节对比机器学习(Figure 2)、最优控制、机器人学,说明机器人 RL 的特殊性。目标写成两面:告诉机器人社区哪些问题适合 RL,告诉 RL 社区有哪些真实测试平台和开放问题。范围写明 "We focus mainly on results that were obtained on physical robots"。没有与其他综述的对比表,只在 5.1 把模仿学习交给 Argall et al. (2009)。引言末尾一段章节路线,没有要点式摘要。

## 结尾与展望

第 7 节先声明 "We do not claim that the method presented is the best or only way",然后在一个任务上复现前文手段:奖励设计对应 3.4,运动基元对应 4.3,示教对应 5.1,仿真对应第 6 节。结果用数字报告:5 次运行每次约 1 小时,第 42–45 个 episode 首次入杯,70–80 个后稳定,100 个后总能收敛到最优。失败也照实写:只用距离的奖励被「从下方或侧面撞杯」钻空子;仿真里成功的策略在真机上常差几厘米;每个 episode 后要人工复位。7.7 再给价值函数方案作对照:324 个离散状态、5 个动作,仿真 220–300 个 episode,真机再 40–90 个。

第 8 节分三块:8.1 六个以问句为小标题的开放问题(如 "How to choose representations automatically?"),其中 4 个回指第 3–6 节;8.2 两条实践难点(复用数据集、可比实验);8.3 四条写给 RL 社区的经验,回应引言里的第二类读者。没有单独的结论节,以一句期望收尾。

## 可以借鉴到我们综述的地方

- **命名难点并回指对策**(支持计划中的「challenges of robot use」):放在 §2 末或 §1,3–4 个难点各起名字,用同一个任务算出具体量(如单次调用延迟与控制周期之比),每条末尾写「对策见 §4 / §5 / §6」。Kober 3.2 关于 "actions must be selected within a time-budget" 的论述可作为速度问题的先例引用。
- **按「靠什么获得」组织小节**(新增):§5 已分 faster calls / fewer calls / context budgets,可在 §5 开头明确写成「速度来自这三类手段」,§4 开头同样点明能力来自哪几类训练信号,与主论点对齐。小节内用加粗段首小标题分条。
- **多标签索引表**(新增):§4、§5 末各加一张「做法 | 代表工作」短表,同一工作可重复出现,作为正文和 App. A / B 之间的索引。
- **贯穿案例节**(支持「一个任务多种动作形式」图):放在 §7 开头或单列一节,选一个公开结果齐全的任务,依次走接口(§3)、训练(§4)、延迟分解(§5)、运行时(§6),数字和失败照实写,再给一个替代方案对照。
- **问句式开放问题加第二读者**(支持计划中的分组):§9 的 10 个问题用问句作小标题并注明来源章节;分组之后加一小段「给 VLA / WAM 研究者的经验」,对应 8.3。
- **问题定位两轴图**(支持 taxonomy 图):仿 Figure 2,在 §2 把 RUA、VLA、WAM 按「动作执行路径 × 预测目标」摆在两轴上。

## 不建议照搬的

- 第 2 节约四分之一篇幅做 RL 教程和公式推导;我们的读者不需要,形式化控制在 1–2 页,只保留延迟分解要用的符号。
- Table 1–5 只有引用,没有任务、数字和结论状态,信息少于我们的 status-of-claims 表和 App. B,不要退化成纯引用表。
- 第 7 节案例取自作者自己的工作(Kober and Peters);我们应选第三方或多系统对照的任务,避免自引偏向。
