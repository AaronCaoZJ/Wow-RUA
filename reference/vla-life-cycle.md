# Vision-Language-Action Models: A Life-Cycle Survey of Design, Training and Deployment

- **作者与机构**:Suvarna Kadam、Soran Parsa;Witsense AI、University of Huddersfield 计算机系
- **时间**:arXiv 首版 2026-11-13(本文据 v3,2026-12-13)
- **链接**:[arXiv](https://arxiv.org/abs/2611.18372) · 未收录 PDF(arXiv 默认许可,不允许转载)
- **规模**:44 页(arXiv 注释),约 2.0 万词,引用 136 篇
- **类型**:综述

## 一句话

沿 VLA 的生命周期(模型设计 → 训练 → 部署)排出 7 条设计轴,每条轴回答一个问题,再把 22 个主要模型逐轴填进一张网格表;对比所用的数据量、参数量、速度都从各论文正文抽取,并配实践指南和词汇表。

## 全文结构

| 部分 | 做什么 | 篇幅 |
| --- | --- | --- |
| 1 Introduction | 五个目标、At a glance(7 轴与 3 个趋势)、时间线、选文标准与语料计数、相关综述、阅读路径 | 约 10% |
| 2 Background | 问题形式化(策略式与分层分解两个公式)、5 个前身工作 | 约 3% |
| 3 Design Axes Along the VLA Life Cycle | 3.1–3.7 七条轴,3.8 把 22 个模型放上轴;Table 1–3、Figure 2–6 | 约 25% |
| 4 Manipulation VLAs | 按 2023–2026 分四个阶段叙述;只有发布说明的 GR00T 版本线;43 项工作的表;数据与参数量随时间的图 | 约 14% |
| 5 Navigation VLAs | 两条谱系加分层系统 | 约 6% |
| 6 Locomotion and Humanoid Whole-Body Control | 分层与端到端两种设计,末段归纳 | 约 5% |
| 7 Convergence of Manipulation and Navigation | 两个统一模型;阻碍在数据与评测 | 约 2% |
| 8 VLAs and World-Action Models | 公式对比、逐行对比表、世界模型的三种角色 | 约 8% |
| 9 Benchmarks and Fair Evaluation | 问句开段:有无标准基准、现有做法的问题、走向公平评测 | 约 6% |
| 10 Open Challenges and Research Directions | 按生命周期分 4 组共 9 项,含报告标准 | 约 6% |
| 11 Conclusion | 一段,逐阶段复述转变和方向 | 约 1% |
| App. A | 实践指南:8 种情境的起点表、每条轴的默认做法、评测与报告清单 | 约 6% |
| App. B | 词汇表 | 约 8% |

## 分类原则

主框架是网格而不是树。7 条轴分三组:Model: what it is(输入与记忆、架构、动作输出、中间预测),Training: how it learns(预训练数据、后训练),Deployment: how it runs(实时执行)。每个模型在每条轴上取一个值,目的是「so that a new model can be placed by the choices it makes on each」;Table 3 里的「–」表示该轴上没有特别选择,不是没有这条轴。第 4–7 节再按本体(操作、导航、人形)做第二种切分。边界情况写明理由:π0 的动作专家虽有独立权重,但每层都关注 VLM 的 token,所以算单体;双系统只在两个网络之间传一个潜变量。

## 章节写法

第 3 节每条轴只有一到四段:先给默认做法,再列变体,每个变体配一个代表模型和一个数字(如 OpenVLA-OFT 把 LIBERO 平均从 76.5% 提到 97.1%,吞吐提高 26 倍)。3.8 用「按列读、按行读」解读 Table 3:只有 7 个模型在后训练上有特别选择,只有 2 个预测未来观测。第 4 节先按年份分四段,再用「Figure 7 shows two patterns」从图中读出数据和规模的走向。第 9 节用问句开段(「Is there a standard benchmark? Not yet.」)。多数节以一段归纳收尾(如第 6 节「Three themes from manipulation reappear」)。证据口径写得很明:预印本打星号,只有发布说明的版本单独成表并注明未经同行评审,未报告的量写 n.r.,只有发布没有方法的系统不评述。

## 图表的用法

10 张图、11 张表。Figure 1 是四条泳道的时间线;Figure 2 是分类图,每条轴一个问题、几个选项、几个示例。Figure 6 用时序图对比同步、异步和 real-time chunking 三种执行方式。Figure 7 两幅图:16 项报告单一示教条数的工作的训练数据,32 项报告参数量的工作的规模。Figure 10 把评测排成五级阶梯,从便宜可复现到接近真实部署,每级标一个关键发现。Table 1 列 7 类动作表示,带 Trade-off 一列;Table 2 列 17 个模型的参数量、自报速度和硬件,并直说各家单位不可比;Table 3 是 22×7 网格;Table 8 逐行对比 VLA 与世界动作模型(先验、训练信号、预测内容、长处、短处、示例);Table 10 是情境到起点的推荐表;Table 11 词汇表 54 条,分 5 组,每条标出所在章节。

## 引言与定位

首段用反差引出 VLA:VLM 有网页知识,机器人策略却按机器人单独训练;再按模型、训练、部署三阶段概括变化。随后列 5 个目标,接 At a glance 摘要(7 轴释义与 3 个带数字的趋势)。Scope and selection 说明检索是「structured, not systematic」,给出三条入选标准,只带来小增益的工作「cited but not discussed」,并列语料计数:89 项工作,其中基础 5、操作 38、导航 12、综述 5、其他 29。Related surveys 一段点评 14 篇综述,以「Our survey differs in four ways」收束。How to read 为新读者、建模者、找研究问题的人各给一条阅读路径。

## 结尾与展望

第 10 节按第 3 节的阶段分组:Model 2 项、Training 3 项、Deployment 1 项、Across the life cycle 3 项,其中 8 项以「Open question:」结尾。每项先用本文表格的计数说明现状(如「only seven of the 22 models in Table 3」),再提问题。Reporting standards 来自作者建表时的发现(43 项操作工作中只有 16 项给出单一示教条数,11 项没有部署时的参数量),并给出最小报告清单。结论一段,逐阶段复述,最后点名 5 个最紧迫的方向。

## 可以借鉴到我们综述的地方

- **定位(最重要)**:它只收「condition a learned policy on vision and language and produce robot actions or action-level intermediates」的工作;Gemini 4 Argon、Hydrogen 这类规划任务并编写、运行控制代码的通用模型,只在第 10 节末因方法未公开而带过。这正是我们的 RUA。第 1 节的相关综述比较表给它单独一行,写明四处不同:对象(VLA 只是我们第 2 节划分规则中的一条通路)、是否覆盖冻结前沿模型、部署篇幅(它只有 3.7 一条轴,我们有第 5–7 节)、延迟口径(它的 Table 2 承认速度不可比,我们用四个延迟指标统一)。副标题相近,所以摘要和引言前两句要先写对象和「能力来自训练、速度来自部署、两者相互制约」的论点。
- **At a glance 与语料计数**:引言加一段带数字的结论摘要(对应计划中的结论表);Scope 段写检索方式、入选标准和按类别的计数(对应计划中的文献收集方法与语料统计)。
- **网格表按列读、按行读**:附录 A 的已训练 RUA 表改成「模型 × 第 2 节维度」网格,第 4 节末的状态表旁加一段按列统计(多少工作做 RL、多少做自我改进)。
- **开放问题用自家表格计数立论**:第 9 节 10 个问题按能力、速度、权衡、评测分组时,每项开头引用附录 A、B 的计数,再给实验;建附录 B 时统计有多少 RUA 论文在指定硬件上报告端到端延迟,写成一条报告标准。
- **实践指南与词汇表**:实践配方附录仿 Table 10,用「情境 → 起点 → 证据」三列,再按训练、部署各给默认做法;词汇表每条标出所在章节。
- **执行时序图**:第 6 节的「重叠」模式仿 Figure 6 画同步、异步、重叠三行时序,并把 real-time chunking 作为 VLA 一侧的已有方案引用。

## 不建议照搬的

- 不用「生命周期」或「模型 / 训练 / 部署」三段作顶层框架,否则与它过于接近;我们的主线是第 7 节的速度与能力权衡,第 3 节的接口与 harness 也不在它的轴里。
- 第 4–7 节按本体切分适合 VLA,不适合 RUA;我们的工作跨本体,按接口和运行时架构组织更合适。
- 它指出 Table 2 的速度不可比后就停下了;我们的附录 B 应先统一口径再比较,不只照录原文数字。
