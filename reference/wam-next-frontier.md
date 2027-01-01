# World Action Models: The Next Frontier in Embodied AI

- **作者与机构**:Siyin Wang、Junhao Shi、Zhaoyang Fu、Xinzhe He、Feihong Liu(共同一作)等 14 人,通讯作者 Yu-Gang Jiang;复旦大学、Shanghai Innovation Institute、新加坡国立大学
- **时间**:arXiv 首版 2026-05-12
- **链接**:[arXiv](https://arxiv.org/abs/2605.12090) · PDF:[pdf/2605.12090.pdf](pdf/2605.12090.pdf)(CC BY-NC-ND 4.0,原样收录,仅限非商业使用)
- **规模**:69 页(正文 44 页,参考文献 25 页),正文(含图表文字)约 2.5 万词,引用 366 篇
- **类型**:综述

## 一句话

为新名词「World Action Model」(WAM)立定义,并梳理架构、数据、评测的综述。最有辨识度的写法是用一个概率式同时完成定义和分类:WAM 建模 `p(o′, a | o, l)`,Cascaded 把它分解为 `p(a | o′, o, l)·p(o′ | o, l)`,Joint 直接建模联合分布。

## 全文结构

| 部分 | 做什么 | 篇幅 |
| --- | --- | --- |
| 摘要、1 Introduction | VLA 的成就与缺陷,命名 WAM,给两类架构的概率式,按章节列路线图 | 约 5% |
| 2 Definitions and Formalism | 用 `L_VLA`、`L_WM`、`L_WAM` 三个负对数似然目标定义三类模型;WAM 须满足两条准则;逐条辨析 VAM、Video Policy、AWM;Fig. 2 路线图也在这里 | 约 6% |
| 3 VLAs and World Models | VLA 的三个阶段;世界模型按条件(动作、语言)和具身场景分;世界模型作为 VLA 的外部工具(模仿学习、RL、奖励、评测) | 约 17% |
| 4 Architecture | Cascaded 与 Joint 两支,表 1–3 共列 64 个方法 | 约 31% |
| 5 Training data | 遥操作、UMI 式便携人类示范、仿真、人类与第一人称视频四类,表 4–7 共列 89 个数据集 | 约 18% |
| 6 Evaluation | 世界建模能力三个维度加五类策略基准;表 8 列 15 项指标与基准,表 9 列 43 个策略基准 | 约 16% |
| 7 Open challenges | 7 个挑战 | 约 7% |
| 8 Conclusions | 一段,按章节复述贡献 | 不到 1% |

## 分类原则

先给入选标准,再分类。入选标准是两条「must」:Forward Predictive Modeling(预测未来状态 `o′`,像素、光流等显式形式或潜变量等隐式形式都算)与 Coupled Action Generation(动作要和预测的 `o′` 对齐)。据此把只继承视频模型表征、直接学 `p(a | o)` 的 Video Policy 排除在外,理由是缺少 "an active predictive commitment"。

第一层看目标是否被分解:Cascaded "explicitly factorizes the objective",先生成未来状态表示再导出动作,两个模块分开训练;Joint 直接建模联合分布,在统一目标下联合训练。第二层以下每支换一个判据:

- Cascaded 按 "the type of intermediate planning carrier" 分为像素空间显式规划和潜变量隐式规划;显式一支再按动作怎么提取,分为学习的逆动力学模型(IDM)和几何计算(光流或位姿跟踪)。
- Joint 按 "the substrate on which world–action prediction is realized" 分为自回归和扩散。自回归按目标表示分三类(显式解耦、统一离散 token、预测式潜变量);扩散按 "structural coupling of their predictive streams" 分 Unified Stream(再分显式、隐式未来预测)和 Multi-Stream(再按耦合接口分 cross-attention、hidden-state、shared representation)。

共 11 个叶子,与表 1–3 的行分组一一对应。

## 章节写法

第 4 节每个子类大致三步:先一段写设计原则和 "central design question",再点出该类的主要难点(如自回归一支的误差传播和串行解码延迟),然后用对比句串起代表作,如 "Subsequent work attacked this problem from complementary angles"、"Where UWM generalizes …, Cosmos Policy instead broadens …"。每个方法多为 2–5 句,只讲机制不报结果:正文全篇只有一个百分数(Ctrl-World 让 π0.5-DROID 成功率提升 44.7%)。子类之间靠上一类的缺陷过渡,如像素合成开销大,引出潜变量规划。

第 3.1 节以 VLA 仍是 "reactive mapping" 的局限收尾。第 4 节开头一句把世界模型从第 3.3 节的 "offline supervisor" 改写成 WAM 的 "internal predictive core",完成从背景到主体的过渡。第 5 节每类数据先说对 WAM 提供什么,再分两三条发展线排数据集,多以 "For WAMs, …" 一段收尾。第 6 节小节标题用问句("How to Evaluate World Modeling Capability?"),视觉指标给出公式(Eq. 1–6),6.1 的三个小节各以一段归纳收尾。

## 图表的用法

共 7 图 9 表。

- Fig. 1:时间线和分类树合一,2024–2026 自下而上,左 Joint、右 Cascaded。图注说明各分支是 "dominant exploratory directions … rather than strictly sequential replacements"。
- Fig. 2:全文路线图,背景、架构、训练数据、评测四个维度各是一棵子树,叶子直接列文献编号,兼作阅读指南。
- Fig. 3:左半并排画 VLA、WAM、WM 的输入输出,右半画 WAM 与 VAM、Video Policy 的概念范围。
- Fig. 4:四个小图画世界模型怎样服务 VLA:模仿学习、RL、奖励建模、策略评测。
- Fig. 5、6:Cascaded 和扩散 Joint 两支几乎每个叶子一张示意图(共 7 张),用同一套方块符号;自回归一支没有。
- Fig. 7:四类数据源放在二维图上,纵轴迁移难度、横轴扩展难度,每类配两个短语标签(如 "Easy to Scale, Domain Gap")。
- 表 1–3:按分类叶子分组列方法。表 1 有是否要动作标注、是否零样本两个 ✓/× 列,评测分仿真与真机两栏;表 2、3 列参数量、骨干、输入输出模态,表注写明缺失填 "N/A"。三张表都没有性能数字。
- 表 4–7:四类数据集用大体相同的列(年份、规模、任务、环境、本体、采集方式、模态缩写)。
- 表 8:15 项世界模型指标与基准,分视觉保真、物体动力学、运动与轨迹、动作可行性四组;表 9:43 个策略基准,用 G、MT、LH、S2R 等标签标评测重点。

## 引言与定位

引言约 700 词(不含 Fig. 1),按「VLA 的成就(RT-2、OpenVLA、π0)→ 不建模世界动态 → 已有三种结合方式(视频预测作视觉规划、潜动态作策略条件、状态与动作联合生成)→ 命名 WAM 并给公式 → 两类架构 → 三点好处」推进。随后声明 "the first systematic and critical analysis",目标是 "a conceptual framework" 加 "a practical guide"。贡献不单列,由按章节的加粗要点(Definition、Background、Architecture、Training Datasets、Evaluation、Open Challenges)代替。

没有与其他综述的对比,没有文献收集方法,也没有执行摘要。定位落在术语上:第 2.2 节专门解释为什么叫 WAM 而不叫 AWM,让 "World" 与 "Action" 地位对等,并接在 VLA 谱系之后。摘要给出 Awesome-WAM 仓库。

## 结尾与展望

第 7 节先用一段把 WAM 定位为 "from token-level prediction to state-level prediction",然后列 7 个带小标题的挑战,不分组:架构耦合、多模态物理状态表示、数据混合设计、长时程规划、推理延迟、评测方法、安全部署。每个挑战两段:第一段写缺口,常用 "no systematic, controlled study … under matched conditions" 这类句式,并连发几个问题;第二段多提出一个有名字的概念,如 modality-adaptive prediction、task-adaptive predictive fidelity、prediction-integrated safety,评测一条还提出 Counterfactual Consistency 和 Foresight-Conditioned Success 两个指标,最后留一个未决问题。

延迟一条用两个数字立论:DreamZero 约 7 Hz,非生成式 VLA 为 50 Hz,并追问 "how much predictive fidelity does downstream control actually need?"。架构耦合一条汇总第 4 节散见的证据:有的方法推理时去掉未来预测分支,控制性能不一定下降;也只有这一条要求做同条件对照实验。结论一段,按章节复述贡献。

## 可以借鉴到我们综述的地方

- **三个目标式加入选准则**(第 2 节):仿照 `L_VLA`、`L_WM`、`L_WAM`,把 RUA、VLA、WAM 写成同一套记号下的目标,执行动作的路径作为变量;再列两三条「必须满足」的准则和逐条的相邻概念辨析。这正是计划中的形式化问题定义,延迟分解接在目标式之后,配一张 Fig. 3 式的并排输入输出小图。
- **分类树加时间线的双图**(第 1、2 节):Fig. 2 式路线图的叶子直接写文献编号和章节号,放在引言末当阅读指南;时间线图注加一句「分支是并行探索,不是先后替代」。
- **每个叶子一张示意图**(第 6 节):仿 Fig. 5、6,把 overlap、fast loops、agent 编排策略、agent 出环四种运行时模式画成同一套符号的四联图,小图编号对应小节号;第 3 节「同一任务的多种动作形式」也可以用这种格式。
- **按叶子分组的统一列表格**(附录 A、B):行按我们的分类分组,加 ✓/× 二值列(是否训练、是否真机、是否开源),评测拆成仿真和真机两栏,表注写明缺失值怎么填。要比他们多出自报结果和延迟两类数字。
- **用数据元组和二维图定义监督来源**(第 4 节监督来源):第 5 节用 `(o, a)`、`(o, o′)`、`(o, a, o′)` 区分 VLA、WM、WAM 用的数据;我们可以按每类监督提供的元组分类,再仿 Fig. 7 把各来源放在「采集成本 × 迁移差距」两轴上。
- **挑战写成「缺口 + 命名概念 + 未决问题」**(第 7、9 节):延迟挑战用两个频率立论的写法,适合第 7 节速度–能力权衡的开头;第 8 节可以照样直说「组件指标和任务成功分开测」,再在第 9 节评测组提出一个耦合指标。

## 不建议照搬的

- 表格只列属性不列结果,正文只有一个百分数。我们计划的延迟–成功率定量综合和结论状态表需要数字,表里必须带自报结果并注明来源。
- 第二层以下每支换判据,边界样本的归属前后不一:Video Policy 第一阶段用显式像素视频,却归入隐式;UD-VLA 正文在 Unified Stream,表 3 却列在 Cross-Attention Coupled 下;PhysGen 是连续自回归,却放在扩散一支的 Shared Representation。我们的判据要写出混合情况的归属规则,并让表和正文一致。
- 没有同类综述对比,却自称 "first systematic";背景占 17%,连早期像素级视频预测(ACVP、CDNA、MCnet、ContextVP)和 GAN 视频生成都写进去。按我们 2 万词的篇幅,计划中的简史控制在一页左右。
