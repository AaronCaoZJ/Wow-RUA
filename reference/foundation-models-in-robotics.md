# Foundation Models in Robotics: Applications, Challenges, and the Future

- **作者与机构**:Roya Firoozi、Johnathan Tucker、Stephen Tian 等 15 人;Stanford、Princeton、Google DeepMind、UT Austin、NVIDIA、Scaled Foundations、TU Berlin、上海交通大学
- **时间**:arXiv 首版 2023-12-13;期刊版刊于 The International Journal of Robotics Research(2024)
- **链接**:[arXiv](https://arxiv.org/abs/2312.07843) · PDF:[pdf/2312.07843.pdf](pdf/2312.07843.pdf)(CC BY 4.0,arXiv 版)
- **规模**:arXiv 版 33 页,正文约 2.4 万词(按提取文本计,含公式),引用 233 篇;被引 709(OpenAlex,2027-01-01)
- **类型**:综述

## 一句话

按机器人自主栈(决策与控制、感知、具身 AI)组织的早期基础模型综述。最有辨识度的写法是「挑战先行」:引言列出 5 项挑战,第 VI 节用 8 个小节展开,结论再原样复述一遍。

## 全文结构

| 部分 | 做什么 | 篇幅 |
| --- | --- | --- |
| I Introduction | 按感知、决策举例说明潜力;编号列出 5 项挑战;一段话与其他综述对比;划定 3 类收录论文;章节导读 | 约 6% |
| II Foundation Models Background | 术语与数学预备(tokenization、Transformer、自回归、掩码自编码、对比学习、扩散,带公式);LLM、ViT、VLM、具身多模态模型、视觉生成模型;Table I | 约 17% |
| III Robotics | 决策、规划与控制:语言条件模仿学习与语言辅助 RL、目标条件价值学习、LLM 任务规划与代码生成、ICL、Robot Transformers、开放词表导航与操作;Table II | 约 31% |
| IV Perception | 开放词表检测与 3D 分类、语义分割、3D 场景表示、可供性、预测模型 | 约 18% |
| V Embodied AI | 仿真中的智能体(Minecraft、VirtualHome 等),Generalist AI,Simulators | 约 9% |
| VI Challenges and Future Directions | 8 个挑战小节,其中 3 个再分 2–6 个子节 | 约 16% |
| VII Conclusion | 一段,约 160 词 | 不足 1% |

## 分类原则

顶层轴是自主栈的功能模块,摘要原话是 "perception, decision-making, and control"。Fig. 1 的树把全部工作分成两枝:「Robotics」(策略学习、价值学习、高层任务规划、代码生成、Robot Transformers)和「Relevant to Robotics」(感知 4 个叶子、Embodied AI)。第 III 节与第 V 节的分界是实体与虚拟:第 V 节明说 "embodied" 指 "a virtual embodiment in a world simulator, not a physical robot embodiment"。

叶子内部的标准并不统一:有的按学习范式(IL 或 RL),有的按模型输出(价值函数、代码),有的按模型族(Robot Transformers),有的按任务(开放词表导航)。因此同一工作会出现在两处,例如 SayCan 在 Fig. 1 归入价值学习,III-C1 又作为任务规划讨论。「即插即用还是自建基础模型」这条轴没有用于组织正文,只在 VI-F 作为挑战讨论。

收录范围用 3 类论文界定:Background Papers、Robotics Papers(即插即用、微调或自建机器人专用模型)、Robotics-Adjacent Papers。

## 章节写法

- 第 III 节的小节常以形式化定义开头。III-A1 先给语言条件策略 π(a_t|s_t,l) 与模仿损失(式 9),再列「主要挑战 (i)(ii)」,然后每篇工作一段。
- 每段讲机制:输入、骨干、训练方式、输出,并常加一句领域标签,如 "This work considers robot manipulation tasks."。
- 相邻工作用「局限→改进」串联:CLIPort 限于 2D,PerAct 改用 3D 体素;LM-Nav 即插即用,ViNT 自建导航基础模型。
- 证据以数据规模为主,少有成功率。例:RT-1 用 13 台机器人在 17 个月内收集超过 130k 条数据、700 多个任务;RT-X 来自 21 个机构的 22 种机器人、527 种技能。
- 第 III 节开头直接承认:本节论文多依赖定制硬件或无物理仿真器,比第 IV、V 节更难横向比较,并指向 VI-H。
- 篇幅极不均衡:第 III 节有约 7,100 词,结论只有约 160 词。

## 图表的用法

全文只有 1 张图、2 张表,没有时间线、成绩对比表或综述对比表。

- **Fig. 1**:分类树,每个叶子附 "e.g." 代表作及引用号,兼作目录。
- **Table I**「Large Pretrained Models」:8 个通用模型(CLIP、GPT-3、GPT-4、PaLI-X、DALL-E、DALL-E2、DINOv2、SAM),除模型名外 6 列:架构、规模、训练数据、预训练目标、预训练方式、硬件;不公开项记为 NPA。
- **Table II**「Pretrained Models for Robotics」:12 个机器人模型,列为骨干、参数量、预训练任务、推理速度、硬件,空格表示原文未报告。推理速度从 1 Hz(SMART)到 50 Hz(PACT,服务器;边缘设备 10 Hz),RT-2 为 1–3 Hz。VI-B 直接引用这张表论证实时性不足,表格由此成了挑战一节的证据。

## 引言与定位

- 动机:传统模型在小规模专用数据上训练,基础模型在互联网规模数据上预训练,泛化更好;再按感知、决策两域各举数例。
- 随后编号列出 5 项挑战:Data Scarcity、High Variability、Uncertainty Quantification(实例级、分布级、分布偏移)、Safety Evaluation(部署前、生命周期内、运行中)、Real-Time Performance。
- 定位只有一段话:相对同期综述 [20],本文更重挑战、安全与风险,以及应用、算法、架构之间的比较;比只谈 prompt、ViT 或决策的综述更宽,比跨学科的 [24] 更窄。没有对比表,没有编号贡献列表,也没有执行摘要。
- 导读是一段按章节顺序的文字,另附 GitHub 项目,并注明 "Preliminary release"。

## 结尾与展望

第 VI 节 8 个小节:A 数据稀缺(6 个子节:play 数据与人类视频、inpainting 增广、3D 数据、高保真仿真合成、VLM 标注增广、技能受限于数据分布)、B 实时性、C 多模态表示、D 不确定性量化(5 个子节,以 KnowNo 案例收尾)、E 安全评估(部署前测试、运行时监控与 OOD 检测)、F 即插即用还是自建、G 机器人设置差异大、H 基准与可复现性。

写法有两种。A、G 以综述已有方法为主;D、E 以问句开头("How can we quantify the uncertainty...?"),先拆子问题,再指出缺口。VI-B 把云端 API 延迟写成独立问题:延迟取决于网络与数据中心,机器人无法控制;建议保留本地经典自主栈作为回退,并把大模型蒸馏到机载硬件。结论一段,复述引言的 5 项挑战,不给新内容。

## 可以借鉴到我们综述的地方

- **延迟表带硬件列**:Table II 把推理速度和硬件放在同一行,PACT 还同时给出边缘与服务器两个数。用于 App. B 延迟表和第 7 节延迟对成功率的定量综合:每条记录注明硬件、部署位置(本地或云端)和数值出处。
- **把网络与服务时间写进延迟分解**:VI-B 的论证可直接放进计划中的形式化问题定义(第 2 节),在延迟分解中单列网络与排队项;回退模式与蒸馏可作为第 6 节「agent out of the loop」的动机。
- **挑战在引言编号、在结论复述**:支持已计划的「robot use 的挑战」框架。第 1 节列 4–5 项挑战,每项注明由哪一节回应,第 10 节逐条回收,并与第 9 节按能力、速度、权衡、评估分组的开放问题对应。
- **收录类别写明**:3 类论文的划分支持已计划的文献收集方法。第 1 节或附录中说明 184 篇如何分到训练型 RUA、冻结前沿模型基线、相邻 VLA/WAM 等类,并给出每类篇数。
- **领域标签句**:第 4 节介绍每篇工作时固定交代具身形态与动作接口,措辞与 App. A 的列名一致,正文与附录表可互相核对。
- **先拆问题再给案例**:VI-D 的「子问题加案例研究」可用于第 9 节的一两个开放问题,案例后接我们已计划的实验设计。

## 不建议照搬的

- 第 II 节用约 17% 的篇幅讲 Transformer、对比学习与扩散的公式。我们的读者已熟悉这些,第 2 节只需保留与动作通路相关的定义。
- 正文逐篇描述机制,几乎不报告成功率,也不做跨论文比较。这撑不起我们「训练带来能力、部署带来速度」的论点。
- 分类树混用范式、输出、模型族、任务四种标准,导致 SayCan 等工作重复归类。我们按动作执行通路划分的单一规则更清楚,不要改成多轴树。
