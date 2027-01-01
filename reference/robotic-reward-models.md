# Robotic Reward Models in the Foundation-Model Era: A Survey and Capability Benchmark

- **作者与机构**:Guoqiang Liang、Yiqi Lin(共同一作)、Shangchen Zhou、Wenzheng Zeng、Yanzhe Chen、Zechen Bai、Mike Zheng Shou(通讯);新加坡国立大学 Show Lab、南洋理工大学
- **时间**:arXiv 首版 2026-11-16
- **链接**:[arXiv](https://arxiv.org/abs/2611.20741) · PDF:[pdf/2611.20741.pdf](pdf/2611.20741.pdf)(CC BY 4.0)
- **规模**:36 页(正文 p.1–17,参考文献 p.17–20,补充材料 p.21–36),正文约 1.4 万词,补充材料约 0.9 万词,引用 196 篇
- **类型**:综述加基准(另附开源工具箱 RRM-Hub)

## 一句话

按「原生输出回答什么问题」把 114 个方法分成五族的综述。综述得出的缺口(常用测试分不开任务完成和伴随它的线索)直接推出自建基准 RRM-Bench-1K 的四个对比套件,全文围绕引言提出的三个问题组织。

## 全文结构

| 部分 | 做什么 | 篇幅 |
| --- | --- | --- |
| 1 Introduction | 从逐任务奖励工程到任务条件化评估器;同名「reward」下的不同输出;常用测试的缺口;三个组织问题;三条贡献 | 约 5%(p.1–2) |
| 2 Definitions and Scope | 前基础模型时代的奖励设计;式 (1) 与五族定义;四条入选标准 | 约 5%(p.2–4) |
| 3 Model Designs and Evaluative Semantics | 从证据到决策的共同流程;五族各一节,按 design route 分小节;跨族设计维度 | 约 16%(p.4–8) |
| 4 Data Foundations and Evaluation Practice | 数据来源、标签构造、训练目标、现有评测与缺口(表 1) | 约 6%(p.8–10) |
| 5 RRM-Bench-1K | 四个对比套件、数据、标注、协议与指标、RRM-Hub | 约 9%(p.10–12) |
| 6 Unified Empirical Study | 27 个评估器,按三种 validity 分节,6.6 汇总 | 约 12%(p.12–15) |
| 7 Challenges and Research Directions | 六个方向 | 约 5%(p.15–17) |
| 8 Conclusion | 一段 | 约 1% |
| 补充材料 S1–S2 | 表 S1 方法清单;评测设置和逐模型数值;图 S1–S6 | 约 39%(p.21–36) |

## 分类原则

判据原文:「organize RRMs by the question their native output answers, where a native output is the quantity a model returns before any downstream transformation」。五族各配一个问题:Outcome(is the task done, or will it fail?)12 篇,Absolute Progress(how far along is it?)29 篇,Relative(which is better?)23 篇,Temporal Value(which stage, and how well is it going?)26 篇,Hybrid(what happened, and on what evidence?)24 篇。第二层是 design route,即输出怎么产生,五族共 16 条。

式 (1) 把评估器写成 ŷ(q) = Fθ(g, e):g 是任务描述,e 是接口允许的证据,q 是查询。文中把语义、形式、用途拆开,「the family follows semantics alone」。条件输入(g 和 e)逐条记录,但不决定归族。另有几条判例:忽略策略输出和确定性变换;附在某个判断上的理由、置信度或弃权门控,跟随该判断归族;几个独立成立的判断分属不同族,则归 Hybrid;看完整视频历史的全任务进度估计仍属 Absolute Progress,因为「the target, not temporal input, defines the family」。§2.3 列 (i)–(iv) 四条入选标准,并规定策略或世界模型只有在含可单独查询的评判部件时才入选。文中没有写检索来源和截止日期。

## 章节写法

§3 每族一节,固定三层:首段给出该族回答的问题并指向代表方法图;各 design route 小节按「差别在哪」组织(如「Routes differ in where the anchor comes from」),一段常列 5–10 个方法,每个只用半句说明它的选择;末段「Evaluation implications:」说明该族的结论需要什么证据,多数还直接引用本文 §6 的实测结果。§4 用加粗引导段;§4.2 把每种标签构造与它覆盖不到的套件 (A)–(D) 对上。§6.2–§6.4 按三种 validity 命名,其中两节标题是问句(如「Temporal Validity: Does Credit Track Task State?」);§6.2–§6.5 首句都是结论,末尾「Findings.」两条要点;6.6 把结果归成三组被单一榜单混在一起的能力。

## 图表的用法

- 图 1:(a) 三个任务各自手写奖励,(b) 一个共享评估器,用来引出主题。
- 图 2:分类树,五族标方法数,每条 route 列出方法名,用 ∗、‡ 标出评估生成行为的方法和协议类方法。
- 图 3–7:每族一个代表方法(SAFE、ProcVLM、Robo-Dopamine GRM、RynnValue、Robometer),统一两栏模板:(a) 框架,(b) 在 RoboTwin 2.0 模拟执行上的原生输出(示意数值)。同一画法让五族输出可以直接对比。
- 表 1:12 个现有基准与本文对比,除测量目标和规模外列五个属性(natural failures、regression labels、graded endpoints、paired evidence、scope variants),按有、部分、无三档标记。
- 图 8:四个对比套件各一个真机例子,标出关键证据、期望行为和 gold relation,注明视频数(A 159、B 290、C 467、D 394)。
- 表 2、表 3:方向分类的精确率、召回率和 F1,常规指标(VOC、Kendall τa),以及 V 与 P/X 视角下的对比,按模型规模和查询方式分面板。
- 图 9:九个评估器在同一次「put the books back」执行上的曲线,19.6 s 书架被碰倒,参考值跌到 0,是全文的运行例子;图 S3–S6 每个套件一例,沿用图 9 版式。
- 表 S1:114 个方法逐行记录原生输出、查询证据、学习机制、训练数据,族内按首发时间排序。

## 引言与定位

引言从 VLA 需要逐任务评判说起,经手工奖励(图 1a)过渡到 RRM(图 1b),用一段带过早期和近期代表方法,然后提出核心观察:同叫 reward,输出分别是成功概率、完成度、偏好、期望回报,回答的问题不同,由此引出分类判据。接着指出帧序一致性和下游策略增益都分不开任务完成与运动、时间、视角这些线索,列出 (A)–(D) 四种情形,引出基准。组织问题写明为「what its output credits, whether its evidence suffices, and which decisions it can drive. This article is organized around them」:五族回答第一问,四个套件检验前两问,第三问取决于下游决策。

综述如何推出基准:每族末段写该族需要的测试;§4.2 指出哪些标签构造让 (A)–(D) 没有标签;§4.4.3 定义五个属性,并用表 1 说明其他测试集至多完整具备一项;§5 开头即称 RRM-Bench-1K 同时具备五项。各套件只规定成对判断之间的顺序或弃权,不规定目标值,因此每族都按原生输出参加测试。

定位用一段:先列相邻综述,再点名两篇并行综述及各自的组织标准,最后写「Unlike these surveys…」,没有综述对比表。贡献三条加粗,各带数字(114、1,117、27、14),末段是阅读指南。

## 结尾与展望

§7 开头先排除「规模能解决」(同系列大模型和小模型得分相近),再按流程顺序排六个方向:学什么数据、怎么表示任务、怎么查询、看到什么、怎么度量、怎么用于决策。每个方向都是「§6 测得的差距 → 已有工作 → 开放问题 → 什么结果算进展」,如 7.1 末句「A gain would show as per-cause fall recall above the evaluator's fall rate」。7.6 给出落地顺序:离线选择和过滤,再到闭环,完整策略优化放最后。结论一段,复述五族、三问和主要结果,以「general-purpose robots will be only as reliable as their evaluators」收尾。

## 可以借鉴到我们综述的地方

- 判据一句话加形式化映射加判例:§2 的 RUA / VLA / WAM 判别规则照此写,形式化部分可与计划中的 problem formulation 和延迟分解合并;再补几条混合系统的判例,如「条件输入不决定类别」「附带置信度不改变类别」。
- 编号入选标准:用于计划中的文献收集方法,写 (i)–(iv) 条标准和「系统靠哪个部件入选」的规则;它缺的检索来源和截止日期我们要补,并像图 2 那样标出每类篇数,作为 184 篇的语料统计。
- 图 2 和图 3–7 的画法:taxonomy tree 标篇数、列代表工作;计划中的「one task in several action forms」图用统一两栏模板,同一任务下文本位姿、工具调用、代码、VLA 子目标各画 (a) 接口和 (b) 实际输出,放 §2 或 §3。
- 每节末尾的 implications 段:§3–§6 各节末尾写该类方法的结论需要什么证据、§8 哪些基准能测,这同时就是计划中的每节 takeaways,也把综述部分和 §8 接起来。
- 表 1 式基准属性对比和「Remaining gaps」:§8 按若干属性(是否报告延迟、是否真机、是否考察失败恢复等)给 RUA 基准打有、部分、无,用「现有基准至多满足几项」这种可数的说法陈述缺口。相关综述定位沿用它的一段式写法,与计划中的对比表配合。
- 引言的组织问题和 §7 的方向写法:引言写明两三个问题(能力从哪来、速度从哪来、能否兼得)及对应的 §4、§5、§7;§9 每个问题已有实验,补一句「什么结果算进展」的判据。

## 不建议照搬的

- 自建基准和 27 个评估器的统一实验是它的主要论据。我们没有实验,不宜套用「综述加基准」结构,能做的是基于文献自报数字的定量综合,并注明不可比之处。
- design route 段落一段常列 5–10 个方法,每个只有半句,密度高、难读。我们 184 篇照此写会更密,代表工作宜配表。
