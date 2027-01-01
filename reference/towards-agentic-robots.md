# Towards Agentic Robots: Model, Data, Environment, and Harness

- **作者与机构**:Chonghan Qin、Dongming Wu、Kaituo Feng 等 16 人,核心指导 Dahua Lin、Yu-Gang Jiang、Xiangyu Yue;港中文 MMLab、复旦、NovaXBot、清华、浙大、中山大学
- **时间**:arXiv 首版 2026-10-14;v2 2026-12-03(本文据 v2 HTML)
- **链接**:[arXiv](https://arxiv.org/abs/2610.20442) · 未收录 PDF(arXiv 默认许可,不允许转载)
- **规模**:页数未知;正文第 1–9 节约 3.8 万词(含表格),连参考文献约 6.4 万词,引用 524 篇;7 幅图、20 张表
- **类型**:综述

## 一句话

把 agentic robots 定义为「由 agent 规划、协调任务并按执行反馈修正」的机器人系统,按 agent 决策作用在系统哪一部分分成 Model、Data、Environment、Harness 四域 17 类。最有辨识度的写法是每类一张固定列的对比表,加上贯穿 Figure 4–7 的同一个「从抽屉里取方块」例子。

## 全文结构

| 部分 | 做什么 | 篇幅 |
| --- | --- | --- |
| 1 Introduction | 从 VLA 做不好长时程任务引出问题;四个 Key Questions 对应 §4–7;三条贡献 | 约 2% |
| 2 Evolution of Robot Learning | 简史:传统策略、VLA、世界模型与 WAM、agentic robots,4 小节 | 约 6% |
| 3 Foundations | 定义与范围、与 5 篇综述的一段对比、四域 17 类(Table 1)、与三个相近概念的对照 | 约 4% |
| 4 Model | Training、Perception、Planning、Robot Control、Adaptation,Table 2–6 | 约 21% |
| 5 Data | Collection、Annotation、Refinement,Table 7–9 | 约 10% |
| 6 Environment | Reconstruction、Task Generation、Benchmarking,Table 10–13 | 约 15% |
| 7 Harness | Orchestration、Memory、Monitoring and Recovery、Skills、Infrastructure、Layered Systems,Table 14–20 | 约 37% |
| 8 Outlook | 4 个方向:公平评测、真机、高效 robot use、跨本体 | 约 5% |
| 9 Conclusion | 3 段 | 约 1% |

篇幅按词数估计,含表格;无附录。

## 分类原则

Table 1 的标准是「by the part of the robotic system shaped by model-mediated decisions」,§3.2 的说法是 agent 在开发与运行机器人系统中扮演的角色。类别不互斥:「The taxonomy distinguishes functional contributions rather than assigning each robotic system to a single category」,一篇工作按它贡献的每种功能分别出现。Table 1 给 17 类各一句动词开头的操作定义,如 Orchestration 是「Selects models, policies, skills, or tools and governs their calls and handoffs」。

小节内再用第二层标准分组:§4.1 按 agent 可改的对象(奖励、程序与实验、整个流程);§7.1 按一次交接的四步(路由、函数协议、状态衔接、交还时机);§7.2 按记忆的写、更新、读;§7.6 按 System 2/1/0 三层。定义强调 agentic 指决策怎么组织,不等于更高自主等级,可由单一模型或多组件实现;VLA 和 WAM 在 §2 作为前史,在 §7 作为被调用的执行器。

## 章节写法

节标题是问句,如「Model: What Should the Agent Learn, Understand, Decide, and Control?」。节开头用本域的例子图,把每个类别在同一任务上做什么各说一句。小节的常见顺序是:一句定义,点明现有工作按什么维度分几组(「Existing systems differ mainly in...」),然后是 run-in 小标题段落。每段先讲一个设计选择,再用 2–4 篇工作各一两句讲机制,最后用「Together, these systems...」收束。小节末尾是一句设计原则或权衡,再接「Related works are compared in Table N」。

关键研究单独成段,写明固定了什么、改了什么、数字多少。例如 DynaHarness 在同样 800 个 LIBERO-PRO 回合上,完整调度 74.0%,关掉失败后重规划、换技能等响应 63.9%;Embo-Harness 在 20 个任务、每任务 3 次上,模型独自操作 90.0%、10.5 分钟,每步自选操作或委托 VLA 58.3%、4.4 分钟,逐步审 VLA 动作 96.7%、14.8 分钟。权衡句的典型写法是「Latent interfaces carry more information but are opaque to monitoring」。属于别处的内容会写明转到哪节。

## 图表的用法

- Figure 1 是封面图(从专用策略到 agentic robots),Figure 2 是四域总览,Figure 3 是四域 17 类的分类与文献图。
- Figure 4–7 每域一幅,用同一个抽屉与方块任务:Fig. 4 找把手、查计划、给出抓取和拉动,跨尝试改奖励、指令或权重;Fig. 5 一次先失手后抓起的尝试变成数据,重标失手段,保留重抓作恢复样例;Fig. 6 用一次拉动检验仿真抽屉,移障碍后检查托盘仍可达,每次复位只许一次尝试;Fig. 7 开口太窄就重拉,改过的技能更好才保留,下排是不同频率的控制层。正文常写「In the Infrastructure panel of Figure 7」来引用面板。
- 17 张对比表(Table 2–12、14–17、19–20)每类一张,列按类别定,如 Table 5 是 Control Output / Executor / Feedback,Table 16 是 Check Time / Checker / Signal / Response;都有 Link 列,表注解释列义和缩写。
- Table 13 和 Table 18 是跨研究的数字表。Table 13 列同一模型、同一任务在不同协议下的成功率,如 EFE 的 391 个任务上,标准接口 28%,加物体精确状态 45%,加存读档 53%,两者都加 68%。Table 18 列有无先前经验的成功率,如 Real2Worlds2Real 加 136 个技能后 44.1% 升到 69.1%。

## 引言与定位

引言先说 VLA 的进展,再说「improved action prediction alone cannot guarantee reliable execution for long-horizon tasks」。之后两个 run-in 段:「Why Do Agentic Robots Matter?」用一个数字开场(GPT-6 Astra 在 RoboDojo 42 个仿真任务上 22.48%,高于 π0.5 的 6.91% 等训练策略),「Agentic Robots Need a Taxonomy.」讲领域碎片化。然后是 Key Questions 框,4 个问句各标节号,再列 3 条带短标题的贡献。与其他综述的对比不在引言,而在 §3.1,只有一段,涉及 5 篇,落在「Our focus is how these components work together」。没有执行摘要,没有文献收集方法和语料统计;读法指引就是 Key Questions 框加一段节次说明,另附 GitHub 论文列表。

和我们的差异(均有正文依据):
- 范围更宽。它把造数据、造场景和任务、跑训练实验的 agent 都算进来(§5、§6.1–6.2、§4.1)。我们只讲作用于机器人的 RUA。
- 训练 agent 本身只占几段。§4.1 写了 EmbodyAgent(9B,SFT 后 100 次中 14 次成功,RL 64 轮后 84 次)、RoboUniverse-35B-A3B(只用 SFT,0.8% 到 21.2%)、CaPtain-4B(55.4% 到 73.8%);§7.4 直说「Training the coder itself is rarer」。没有按基座、监督来源、SFT 与 RL 来组织。这正是我们 §4 的内容。
- 没有延迟指标。延迟主要出现在引言一句、§7.5 一段 VLA 服务(文中说这些系统「mostly evaluated on policy throughput」)、§7.6 各层频率,以及展望 §8.3。它列为方向的东西,是我们 §5–7 的主轴。

## 结尾与展望

§8 开头先说「integrating these components does not necessarily make a robotic system more capable」,再引出 4 个方向。每个方向的写法是:一个问句或具体场景开头(§8.3 是「A robot may complete a motion in a few seconds, yet spend much longer waiting for the agent」),再用带条件和数字的研究佐证,§8.1 最细(RoboWild:同样 239 个设置,ReAct 6.28%、每任务估计 API 成本 43.0 美元,Claude Code 12.13%、57.1 美元),最后写评测应当报告或测什么:资源、计算成本、执行时间、人工协助。不给成形的实验设计。§8.3 的结论是「Efficiency therefore depends not only on how fast a model runs, but also on when it is called」。结论 3 段:复述分类,给一条跨域观察(决策取决于能看到什么、机器人能做什么、得到什么反馈),重述 4 个方向,以一句期望收尾。

## 可以借鉴到我们综述的地方

- **Key Questions 框与问句节标题**,放 §1。四问各标节号:能力从哪种训练来(§4)、怎样更快(§5–6)、两者怎么换(§7)、怎样比才公平(§8)。贡献用加粗短标题开头。
- **一个任务贯穿多图**,用于计划中的「一个任务画成几种动作形式」、带延迟的回路图和运行时模式图。三张图用同一任务,图注每句只写一个类别对这个任务做了什么;回路图上标出四种延迟指标各在哪一步累积。
- **Table 1 式的一句话操作定义**,放 §2 分类和术语表。每种动作接口、训练方式、运行时模式各写一句动词开头的定义;再仿 §3.3 写几段「X vs. Y」,把 RUA、VLA、WAM 和它的 agentic robots 分开,并说明它按决策组织界定,我们按执行动作的通路界定。
- **只收受控对比的数字表**,用于 §4 的 claims 状态表、§7 的量化综合和 §8 评测。照 Table 13 只收同一模型、同一任务的结果,加一列写固定了什么;再补它没有的时间和 token 列。它正文里 Embo-Harness、X-Harness 的数字可作速度–能力散点图的起点,用前需核对原文。
- **小节收尾句**,用作我们的每节 takeaway:一句设计原则或权衡,再指向对应的表。
- **相关综述对比表里它单列一行**,放 §1:范围是四域,含造数据和造环境的 agent;RUA 训练只在 §4.1 和 §7.4 有几段;延迟主要在 §7.5 一段、§7.6 各层频率和展望 §8.3。我们这一行写:训练和部署两条主轴、四种延迟指标、单独一章讲权衡。

## 不建议照搬的

- **四域全覆盖**。Data 和 Environment 两域约占 25%,除 §6.3 的基准部分外,讲的是 agent 造数据、造场景和任务,不在我们的训练与部署主线上,在 §4 监督来源里点到即可;§6.3 可作我们 §8 的文献来源。
- **非互斥分类加每类一表**。同一工作反复出现,如 Harness VLA 出现在 §3.2、§6.3、§7.1、§7.6、§8.1、§8.2。17 张对比表对应的是 524 篇引用的体量;我们 184 篇、约 2 万词,每篇工作应有一个主归属,表只放有数字的地方(附录 A、B 已有总表)。
- **定位写得太薄**。相关综述只有一段,没有文献收集方法,展望不给实验设计。这几项我们已计划做得更完整,不要退回到它的写法。
