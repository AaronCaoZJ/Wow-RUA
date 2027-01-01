# Toward Recursive Self-Improvement in Physical AI

- **作者与机构**:Meng Luo、Zechen Bai、Shanqing Xu 等 12 人,通讯作者 Hongzhan Lin;新加坡国立大学、华中科技大学、上海交通大学、南洋理工大学、香港浸会大学
- **时间**:arXiv 首版 2026-10-21
- **链接**:[arXiv](https://arxiv.org/abs/2610.29677) · [项目页](https://physical2rsi.github.io) · [论文列表](https://github.com/Physical2RSI/Awesome-Physical2RSI)。PDF 未收录(arXiv 默认许可,不允许转载)
- **规模**:93 页(封面与目录 2 页,正文 60 页,参考文献 21 页,附录 10 页),约 5.4 万词,引用 379 篇,图 15 张,表 21 张
- **类型**:综述

## 一句话

按「主张的阶梯」组织物理世界的递归自我改进(RSI):行为改进、对后续学习有益、学习流程改进、递归的两环 R1 和 R2。每一级都用「要成立需要什么对比」来定义,再用表 13 标出现有研究在每一级上找到的最强证据。全文用一个「机械臂反复抓不住同一个物体」的例子贯穿各章;引言提出四个研究问题,结论用一段连贯的话逐个作答。

## 全文结构

| 部分 | 做什么 | 篇幅 |
| --- | --- | --- |
| 1 Introduction | 定义 RSI 和它需要的两环;数字世界的先例;物理世界在四点上不同;抓取失败的例子引出各章;核心论点;相关综述;三条贡献;四个研究问题;路线图 | 约 4% |
| 2 Foundations | 机器人学习入门;定义 RSI(经验改变了什么、学习者与改进者、主张阶梯、证据等级、四个条件);RSI 与 RL、元学习、AutoML 等的关系;物理限制;基准 | 约 11% |
| 3 Mechanisms | 沿阶梯往上:改进策略、世界模型和外部知识;改进学习流程(选练什么、判结果、造数据、构造更新、自动化实验);改进改进者;闭合递归回路 | 约 33% |
| 4 Challenges and Future Directions | 怎么测量改进;收益为什么停止累积;怎么保持安全;怎么让改进变成递归,并给出一个两轮实验的设计 | 约 19% |
| 5 Conclusion | 三段 | 不到 1% |
| 参考文献 | 379 篇 | 约 26% |
| 附录 A–D | 扩展的系统与设定表、报告结果与实验条件表、术语表、图集 | 约 7% |

## 分类原则

不按组件名分类。引言明确说组件名回答不了它的核心问题:「after a change has been acquired, who uses it next, and what does that use improve?」理由是两个任务成功率相近的数据收集器,产出的训练数据价值可能差很多;更准的预测器也可能给策略更没用的训练数据。

取而代之的是两根轴:

- **经验把改变留在哪里**:策略、世界模型、外部知识(记忆、技能、代码、运行时)、学习流程,以及修改学习流程的改进者。
- **改变服务于哪种用途**:选择或执行动作、预测结果或提供练习、支持复用、改变以后的数据怎么收集、怎么评判、怎么变成更新。

在这两根轴之上是一架「主张阶梯」:行为改进 → 对后续学习有益 → 学习流程改进 → R1 → R2。每一级由建立它所需的对比来定义(表 3 给出问题和对比式),并且「evidence for an earlier claim does not establish a later one」。R1、R2 的证据再分三等:只有机制(mechanism only)、无对照的结果、有对照的结果。文中明确写「The claim and its level of support are separate」。

每项研究按它的实验实际检验了哪种用途来归类,「regardless of whether its authors call it self-evolving or recursively self-improving」。方法范式(RL、自训练、持续学习、元学习、AutoML)与主张阶梯是正交的两件事,表 4 把二者交叉列出。

## 章节写法

- **标题是陈述问题的短语**,不是名词标签:「When data stop teaching」「When bottlenecks move」「Keeping judges aligned」「Judging models by their use」「Revising the tools that revise」。
- **段落三步**:首句点出一种做法或一个问题(「The least invasive response is to update the judge and rescore existing data」);中间两三个系统,各带场景(仿真还是真机)、数字和条件(单种子、代价没对齐);末句说明证据能归因到哪一步、不能归因到哪一步,例如「Because model refresh, reward calibration, and synthetic data change together, the gain belongs to the pipeline as a whole」。
- **同一个例子贯穿全文**:抓取失败的例子在引言里对应到 3.1.1、3.1.2、3.1.3、3.2 四节;图 4、5、7 的每一列或每一块都「follows the grasp example」;2.2 节的定义也用这个例子讲清什么是修复、什么属于学习流程、谁是改进者。
- **自我限定写在定义旁边**:四个条件「overlap and serve as diagnostic lenses rather than independently validated constructs」。
- **篇幅很不均匀**:3.2.2「Judging Outcomes」一节约 3,800 词,逐个系统成段描述,读起来接近目录式罗列。

## 图表的用法

- **图**:正文 9 张,附录图集 6 张。
  - 图 1 从数字 RSI 过渡到物理 RSI,用编号标出经验留下改变的五个位置。
  - 图 3「The review at a glance」把用途、主张和条件连成一张图,兼作全文地图。
  - 图 4、5、7 用同一个抓取例子分别讲「改变保存在哪」「四种教学信号」「三种外部知识形式」。
  - 图 8 画「匹配学习者」的检验设计。
  - 图 9 画检验 R1、R2 的两轮实验。
  - 附录 D 的图集从原论文取图,逐张写明来源与许可(CC BY 4.0、© Springer Nature)。
- **表**:21 张。
  - 表 2 相关综述三列:综述、范围与组织方式、本文的互补重点。
  - 表 3 三列:主张、问题、所需对比。
  - 表 4 方法范式 × 主张。
  - 表 6–10 是各机制的系统表,标出哪些组件更新了、哪些固定,以及结果由谁判定。
  - 表 11 把自称 RSI 的系统逐个对照主张阶梯,表注直说「no row establishes R1 or R2」。
  - 表 12「open problems at a glance」:方向、所在节、四个条件中的主要关注点、核心问题、建议的起步基准。
  - 表 13「Where the reviewed studies stand」:每级主张找到的最强证据,如「Controlled, hardware」「Matched learners, hardware」「Uncontrolled, simulation」,并列出代表系统。
  - 表 21 是术语表。

## 引言与定位

- **开头**:用 I. J. Good 1966 年的设想和 Gödel machine 起头,接着是 STOP 和 Darwin Gödel Machine 两个数字先例,然后指出「a system can get better at a task … without anything recursive happening」,引出 RSI 必须满足的两环。
- **物理世界的四点不同**:评判依赖不可靠的传感器;每次尝试都花机器人时间;练习会改变练习的条件;可改进的对象延伸到控制器和本体接口。表 1 并排对比数字 RSI 和物理 RSI 的实验条件。
- **抓取失败的例子**:四种失败原因分别对应四种改变位置,直接给出 3.1 和 3.2 的结构。
- **核心论点**:单独成段(「Our central argument is that …」),并立刻用同一个例子说明四个条件各自可能怎样失败。
- **定位**:范围写明排除了形态设计和物理自重构;相关综述一段,再用一句话说明本文的组织问题不同;三条贡献;方框列出 RQ1–RQ4,每个问题一行,后附一行展开;最后是路线图。

## 结尾与展望

- **第 4 章的组织方式**:按「测量、累积、安全、递归」展开,其中累积一节按四个条件分别讨论收益为什么停止累积。
- **两轮实验设计**:4.4 节给出检验递归的实验,包括对照、要控制的变量和硬件成本估计。
- **结论三段**:
  - 第一段在一段话里依次回答 RQ1–RQ4,把问题编号放在括号里,读起来仍是连续的论证。
  - 第二段讲证据现状,并主动降格:「These answers remain provisional, because the four conditions are … rather than independently validated constructs and much of the evidence comes from recent preprints with few training runs or trials.」
  - 第三段用一句「什么时候才算证明了」收尾:递归要等到「knowledge of why one repair worked causally improves how the next repair is made」。

## 可以借鉴到我们综述的地方

- **结论里用括号编号回答三个问题**:我们的摘要和结论刚改成按三个问题组织,又嫌一问一答生硬。它的办法是问题编号只放在括号里,如「What limits a robot's next improvement (RQ1) is rarely visible…」,句子本身是连续论证。第 10 章可以照这个写法重写,让三个问题各有一句明确答案而不显生硬。
- **贯穿全文的例子**:用一个具体场景把全文串起来,比如「递杯子时对方手在移动」,或「一个反复抓空的 pick-and-place 回合」。引言里用它引出三个问题;第 2.2 节用它讲每一项延迟;第 3 章用它区分该吸收和该外置的部分;第 7 章用它讲能力和速度的取舍。这能直接缓解生硬的问题。
- **证据等级注明「最强证据是什么类型」**:它的表 13 不只给等级,还写最强证据的形态(有无对照、真机还是仿真)。我们的主要结论表和三个「证据状态」小节都可以在徽章之外加一个短语,如「受控,真机」「单篇,仿真」,让读者看到等级从哪来。
- **按实验检验了什么归类,不按自称归类**:我们的分类规则已经这样做(JevBot 自称 RUA,归为 VLA)。第 2 章可以把这条原则明确写出来。
- **开放问题一览表**:对应它的表 12。第 9 章前可以加一张单行表,列方向、所在节、核心问题、建议的起步基准,符合「表格只做横向比较、格内不换行」的要求。
- **标题写成问题短语**:第 4–7 章的部分小节标题可以这样改,例如「When Reasoning Can Be Removed」,前提是不牺牲目录的可检索性。
- **结论里主动降格**:第 10 章可以补一句,说明结论多来自近几个月的预印本、每篇的试验次数有限。
- **术语表**:可以在附录加一页,收 harness、exit、receipt、RUA-derived 等术语。

## 不建议照搬的

- **篇幅**:正文 60 页、379 篇参考文献、单节近 4,000 词的逐系统描写,不适合我们 64 页的篇幅和「围绕三个问题论证」的写法。
- **形式化**:R1、R2 用不等式定义,适合它要提出的实验设计。我们的主张多是工程上的比较,照搬会显得过度形式化。
- **再加一套框架**:它在主张阶梯之外又加了四个条件作为「诊断视角」。我们已有三个问题和延迟分解,再加一套框架会分散主线。
- **图集**:它从原论文取图并逐张标注许可。我们目前不画图,取图也会带来许可负担。
