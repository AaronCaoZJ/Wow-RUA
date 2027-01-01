# A Survey on Vision-Language-Action Models: An Action Tokenization Perspective

- **作者与机构**:Yifan Zhong、Fengshuo Bai、Shaofei Cai 等 14 人,通讯作者 Yuanpei Chen、Yaodong Yang;Institute for AI, Peking University;PKU-PsiBot Joint Lab;School of Computer Science, Peking University
- **时间**:arXiv 首版 2025-07-02
- **链接**:[arXiv](https://arxiv.org/abs/2507.01925) · 未收录 PDF(arXiv 默认许可,不允许转载)
- **规模**:正文约 2.9 万词(含表格,不含参考文献),引用 320 篇;被引 172(OpenAlex,2027-01-01)
- **类型**:综述

## 一句话

把所有 VLA 模型抽象成「VLA 模块产出一串 action token,最终得到可执行动作」,再按中间 token 的形式分成 8 类,每类一节。最能定义它的写法是一个贯穿全文的单一问题「模型中间产出的是什么形式的东西」,配一张 8 类 token 的优缺点总表(表 1)和一张把同一任务画成 8 种 token 的图(图 2)。

## 全文结构

| 部分 | 做什么 | 篇幅 |
| --- | --- | --- |
| 摘要与 Executive Summary | 摘要和图 1 之后、引言之前放 8 条加粗结论,每条是判断,不是章节摘要 | 约 2% |
| 1 Introduction | 基础模型困于数字世界,给出 VLA 正式定义,提出模块与 token 框架和 8 类,带节号的路线图 | 约 4% |
| 2 Evolution of Foundation Models | 语言、视觉、视觉语言基础模型简史;2.4 论证具身 AI 比数字 AI 难 | 约 11% |
| 3 Overview of Action Tokens | 定义模块与 token,用 Hi Robot、VoxPoser 两例拆解,给 8 类定义、表 1,并解释后文各表的列 | 约 5% |
| 4–11 八类 token 各一节 | language description、code、affordance、trajectory、goal state、latent representation、raw action、reasoning | 合计约 63%;raw action 最长约 15%,code 最短约 5% |
| 12 Scalable Data Sources | 按 GR00T N1 的「Data Pyramid」分三层讲数据,附表 10 | 约 8% |
| 13 General Discussions and Future Directions | 13.1 给出作者推荐的分层架构,13.2–13.6 是五个「From X to Y」趋势 | 约 7% |
| 14 Conclusion | 一段复述 | 不到 1% |

篇幅按各节词数估算,含表格。

## 分类原则

唯一标准是 action token 的形式。先给两个可操作的定义:VLA module 是 "maximal differentiable subnetworks ... or non-differentiable functional units such as motion planning",联合优化的多个神经组件算同一模块;模块的输出叫 action token,模块内部有语义的中间表示(如专门预训练的 latent、goal image)也算。一个系统因此被切成一条 token 链,论文据此断言 "VLA models are primarily distinguished by how action tokens are formulated and organized"。

归类看系统用到哪几种 token,而不是给整个系统贴一个标签。一个模型产出几种 token,就可能进几张表:3D-VLA 同时在表 2 与表 6,FLIP、AVDC 同时在表 5 与表 6,Inner Monologue 同时在表 2 与表 9。reasoning 单列一类,Executive Summary 称它为增强其他 token 的 "meta-token"。大类下再按格式细分:language 分 plan 与 motion,affordance 分 keypoint、bounding box、mask、affordance map,goal state 按时间维分单帧与多帧,latent 按来源分 vision、action、goal 三种。

## 章节写法

- 每节开头一段动机,有时借人类认知类比(第 8 节以「清理桌子前先想象整洁的桌面」开篇),随后一句指向本节总表。
- 骨架大致是「进展或子类,优势,局限,未来方向」,子节标题直接写成 Advantages of X、Limitations and Future Directions。子类子节标题带一个短评,如 "Keypoints: Precise Interaction Anchors"、"Bounding Boxes: Coarse Grounding"。
- 骨架不完全统一:第 5 节是「演进,Brittleness and Challenges,未来方向」;第 10 节按技术阶段排 7 个子节(特征融合、Transformer 通才、自回归、视频预训练、扩散 chunking、异构数据、近期进展),以 10.8 小结收尾。
- 优势与局限逐条用加粗短语领起(如 data scalability、task specificity、Increased Inference Time and Reduced Execution Speed);局限段常先报数量「we identify three」再展开。
- 局限里给具体数字:AVDC 生成 8 帧目标视频约 10 s,Gen2Act 仅 3 Hz,VPP 单步去噪后仍只有 7–10 Hz;ECoT 异步执行提速约 40%;UniVLA 用 OpenVLA 4.45% 的训练时间达到相当性能;π0-FAST 的 DCT 压缩最高 13.2 倍。
- 代表作逐个点名,一两句说清做了什么、补了前一类方法的什么缺口,用 However、To address 串成演进链。

## 图表的用法

- 图 1:统一框架图,把几个代表系统画成模块与 token 的链,紧跟摘要。
- 图 2:同一任务 "prepare tea" 画成 8 种 token,一张图讲清分类。
- 图 3:基础模型、VLA、数据源的 U 形时间线。图 4:AGI、具身 AI、数字 AI、硬件、机器人与 VLA 的韦恩图,用于定位领域。
- 图 5:latent 一节的矩阵图,行是代表方法,列是 latent 的构建、训练、推理。
- 表 1:每类(含子类)一行,列为 Advantages、Limitations、Notable Empirical Achievements,并标节号。最后一列写「任务加模型」而不是分数,如 Make bed(π0.5)、Laundry folding(π0)。
- 表 2–9:每节一张,共 96 行。表 2–7 共用 Previous Module、Next Module(各再分 Model 与 Training)、Task、Embodiment 列,第 3 节说明这两列反映 token 如何生成、如何被转换;再按类加专属列,如表 2 的 Restrictiveness、表 7 的 Latent Construction。表 8 分两部分共 24 个模型,换成 Action Head Type、Action Token Format 和控制频率 Frequency(从 1–3 Hz 到 381 Hz);表 9 加 Augmented Token 列。缺失值统一标 N/A 或 NR。
- 表 10:17 个数据集按人类视频、合成与仿真、真实机器人三类列出,含规模、数据结构、被哪些 VLA 使用。

## 引言与定位

引言 4 段:基础模型的成就;它们仍局限于数字世界,由此给出 VLA 的正式定义(加粗:"models that generate actions conditioned on visual and linguistic inputs, and are built upon at least one large-scale vision or language foundation model"),并按 token 类型预览代表工作;指出表面多样背后的共性,定义模块与 token,断言 token 设计影响基础模型选择、数据、训练与推理效率、可解释性等「nearly every aspect」;缺口陈述加带节号的路线图。

没有与其他综述的对比,没有文献收集方法,也没有编号的贡献列表,贡献隐含在摘要和路线图里。Executive Summary 承担「先读结论」的导读作用。2.4 节用两条理由论证具身 AI 是 "a significantly bolder ambition than digital AI":物理世界的开放性,以及数字 AI 不需要的硬件要求。

## 结尾与展望

第 13 节先承认 "no single type exhibits absolute dominance",随后仍给出明确判断:顶层用 language plan 和 code,中层组合 3D affordance、trajectory、goal video,底层策略映射到 raw action;latent representation 因粒度、完整性、任务对齐三方面的训练难题被明确排除在推荐架构外;长期走端到端;reasoning 应改由 action token 构成,并按任务难度自适应地用测试时计算。13.2–13.6 标题统一为「From X to Y」:VLA 模型到 VLA agent、模仿学习到 RL、受限硬件到完整灵巧与多模态、能力中心到安全、数据稀缺到可扩展。13.6 把数据不足拆成数量、模态、本体、质量四条,并给出 OXE 的 token 数约为大模型语料 1/200,000 的估计。各类 token 的具体未来方向分散在各节末尾。第 14 节一段复述框架,以接近 AGI 的愿景收束。

## 可以借鉴到我们综述的地方

- 优缺点总表:仿表 1,每种 action form 一行,列为优势、局限、代表性任务演示(任务加系统)、节号,放 §3 开头,落实已计划的 per-action-form 优缺点表;我们再加一列典型延迟。
- 同一任务多种画法:仿图 2,选一个任务画成文本位姿、JSON 工具调用、代码、词表里的动作 token、调用 VLA 策略几种形式,放 §3,即已计划的 one task in several action forms 图。
- 用模块边界做归类:借 "maximal differentiable subnetwork" 这种可操作定义,在 §2 的 RUA / VLA / WAM 规则里写明梯度在哪里断开、谁执行最终动作;并像本文一样允许一个系统按其用到的 pathway 出现在多处。
- 附录表的列:App. A 借 Previous Module / Next Module 两列,写清谁产出动作、谁执行;App. B 借表 8 的 Frequency 列和 N/A、NR 约定,未报告的延迟显式标 NR,不留空。
- 开篇结论清单:仿 Executive Summary 在 §1 放 6–8 条加粗判断,每条补节号和证据,作为已计划的 summary-of-findings 表的文字版。
- 展望敢下结论:仿 13.1,在 §7 给出推荐的训练加部署组合,写明排除哪条路线及理由;§9 分组可用「From X to Y」式小标题。2.4 的两条理由写法可用于已计划的 challenges of robot use 段。

## 不建议照搬的

- 第 2 节用约 11% 篇幅回顾 LLM、VFM、VLM,与主题关系弱;我们只需计划中的简短历史。
- 缺相关综述对比和文献收集方法,Executive Summary 各条也不指向证据;这些我们已计划补上,不应跟随。
- 各 token 节骨架不统一(第 5、10 节偏离),横向比较吃力;我们的各节 takeaway 应固定格式。
