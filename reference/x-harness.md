# Toward Agentic Robotics: A Large-Scale Study of Harness Design for Robot-Use Agents

- **作者与机构**:Yuxiang Lai、Jike Zhong、Yu-Jhe Li 等 14 人,通讯作者 Zheda Mai、Ruixi Fan;Google、Emory University、University of Southern California 等 9 家机构
- **时间**:arXiv 首版 2026-11-25;v2 2026-12-07
- **链接**:[arXiv](https://arxiv.org/abs/2611.34778) · PDF:[pdf/2611.34778.pdf](pdf/2611.34778.pdf)(CC BY 4.0)
- **规模**:37 页(正文 10 页,参考文献 3 页,附录 24 页),约 2.1 万词(正文约 5,500 词),引用 53 篇
- **类型**:研究论文(大规模实证研究,非综述)

## 一句话

用 470,000 多次 rollout 研究 policy harness 怎么设计。七个受控 study 各以「Question → 证据 → Takeaway」收束,表 1 把七条 takeaway 压成一张条件化设计指南,§6 再用参考配方 X-Harness 检验这些结论能否叠加。

## 全文结构

| 部分 | 做什么 | 篇幅 |
| --- | --- | --- |
| 封面页(摘要、图 1) | 一页给出规模、八个基准的增益、七条一句话结论 | 约 1 页 |
| 1 Introduction | VLM 与 VLA/WAM 各有短板 → 定义 policy harness → 设计空间大、评测贵 → 列七个 study、三条贡献 | 约 3% |
| 2 Related Work | 三段,每段末句写本文做法的不同 | 约 1.5% |
| 3 Study Design | harness 的五个组件;基准、模型、统计协议 | 约 3.5% |
| 4 Starting from VLMs | Study 1–4:动作层级、上下文与感知、调用时机、代码形式 | 约 6% |
| 5 Starting from VLAs | Study 5–7:harness 在哪有用、测试前演化、运行时 VLM 介入 | 约 5% |
| 6 Do the Takeaways Compose? | 表 1、表 2;未见种子、视觉偏移、边缘部署 | 约 5% |
| 7 Conclusion | 两段 | 约 1% |
| 附录 A–J | 协议、基准、模型、算力账、每张图背后的设置和数字、扩展结果、示例代码、真机验证 | 约 74% |

## 分类原则

没有分类树。组织框架是 harness 的五个组件:Context、Tools、Policy code、Pre-test evolution、Run-time tier。七个 study 从两个入口排开:「Starting from VLMs」问 VLM 输出什么、看到什么、何时调用、代码写成什么形式;「Starting from VLAs」问 harness 在哪帮得上底座、代码如何演化、测试时何时再叫 VLM。每个 study 只变一个因素,种子配对(「one-factor-at-a-time ablations on matched seeds」)。前面的结论锁定为后面的默认设置,例如 §5 开头写明「Following §4, policy code is free-form and closed-loop」。运行时分三档:Offline(0 次 VLM 调用)、Semi-online(只在失败信号时调用)、Full-online(每个子目标调用一次)。既有工作不单独归类,而是作为实验臂:附录表 14 把 5 类既有范式映射到本文的实验臂和结果位置。

## 章节写法

§4.1–§5.3 七个小节同一骨架,每节约 250–400 词(含图注):

1. 一行「Question:」,如「Should the VLM be called many times per episode, once per episode, or once per task?」
2. 2–4 段,每段首句是加粗结论(如「Sub-goals beat direct pose prediction.」),后接子图编号和关键数字。
3. 方框「Takeaway k (Figure k)」,2–3 句,多为条件句:弱 coder 用模板,强 coder 用自由 Python。

细节数字下放附录,正文只留方向和少数数字。显著性统一用两级配对 bootstrap 加 Holm 校正,「significant」是定义过的术语,部分图表以加粗标出显著结果。

## 图表的用法

(图号按 PDF;arXiv HTML 版封面图无编号,其余图号小 1。)

- 图 1(封面):470K+ rollouts、4,000+ 配置、267 个任务;算力与花费(28,000+ H100 GPU 小时、$120K+);八个基准各一块「VLA alone → X-Harness」;七个 study 各一句结论。只读这一页就能拿到全部结论。
- 图 2:harness 总览,用徽章标出七个 study 的位置(绿色从 VLM 出发,灰色从 VLA 出发)。
- 图 3–9:一个 study 一张图,标题固定为「Study k / Takeaway k: <结论句>」,每张 4 个子图,每个子图换一个模型、基准或条件作为一条论据。图 5a 画成功率对「VLM-wait-adjusted step rate」(计入等待 VLM 时间的每秒控制步数)。
- 表 1:T1–T7 七行,列为 Observed problem / Tested alternatives / Conditional harness choice / Measured effect / Fig.,分「从 VLM」「从 VLA」两组;效果写成「备选 → 本文选择」,如 T3 的步频 0.5–10 → 16.7–25 Hz。
- 表 2:检验能否叠加。上半部分是 8 个基准的单 VLM 配方,VLA alone 同时给 Official(榜单)和 Rerun(本文协议)两列,Gain 以 Rerun 为基线,标准 LIBERO 的 −1.1 照实列出;下半部分换更强底座和三模型池,按三档运行方式列出。
- 附录:图 11 把 4,025 个配置画成瓦片图;表 7 列出图 3–9 每个子图的配置数和 rollout 数(900 到 38,680);附录 F 的 F.1–F.7 与 §4.1–§5.3 一一对应;图 14–15 是成对的失败/成功 rollout;图 17 是一段 261 行演化代码的节选。

## 引言与定位

引言 4 段加 3 条贡献。第 1 段用一个数字立论:π0.5 在标准 LIBERO 超过 95%,LIBERO-PRO 改变物体位置后降到约四分之一。第 2 段定义 policy harness,指出配置数以千计、同样的模型成功率能差几十个点,而测一个设计就要几千次 rollout,所以既有工作多只用一种 harness。第 3 段给出规模,并按 (1)–(7) 列出七个 study 和所在节,兼作阅读指南。第 4 段一句话给出主结论:harness 必须同时适配 VLM 的编程能力和 VLA/WAM 的能力。贡献三条:开放基线与日志、七条 takeaway、X-Harness。定位只靠 Related Work 三段(VLM 作 RUA、分层 VLM–VLA、已有 harness 实证研究),没有对比表。

## 结尾与展望

没有局限、开放问题或未来工作一节。「能否叠加」放在 §6 用实验回答,不留到结尾。结论两段:第一段复述规模,用一串动词短语重述各条原则(「ground perception before coding, match code structure to VLM coding strength, …」);第二段讲 X-Harness 的泛化和真机迁移,以发布评测套件、代码和 470,000+ 条 rollout 日志收尾。

## 可以借鉴到我们综述的地方

- 「Question → 证据 → Takeaway」三段式,用于计划中的每节 takeaways。§4 各小节(SFT、RL、自我改进)和 §5 的三种提速手段各以一行问题开头,以 2–3 句条件句收尾(「底座弱时…,底座强时…」),与「能力和速度此消彼长」的论点一致。
- 表 1 式条件化设计指南,用于计划中引言里的 summary-of-findings 表和 practitioner's recipe 附录。列可设为「问题 / 已比较的做法 / 条件化选择 / 文献报告的效果 / 出处与 §」,效果列沿用「备选 → 选择」的写法。
- 计入等待时间的步频和「成功率 vs 步频」散点:可作为 §5 四个延迟指标的参照,以及 §7 speed–capability 散点图的坐标设计。Offline / Semi-online / Full-online 三档可以和 §6 的「agent 调度策略」「agent 不在环内」对照着写。
- 「每张图背后的设置和数字」附录:计划中的延迟 vs 成功率定量综合,可在 App. B 旁为每个数据点列出处、设置和原始数字,并像表 7 那样注明每张图用了多少篇、多少个点。
- 表 14 式映射:§3 加一张表,把 Code as Policies、VoxPoser、ReKep、分层 VLM–VLA 等范式映射到我们的动作接口类别和对应小节。
- Official / Rerun 双基线、负增益照列:App. A 的 trained RUAs 表注明底座分数是原文自报还是他人复现,不利结果也保留。

## 不建议照搬的

- 它的 takeaway 来自同一协议下的配对实验和显著性检验。我们的结论来自不同论文、不同设置的自报数字,用同样口气写结论框会说过头;每条应注明支持的论文数、有无受控对比,可接 §4 的 status-of-claims 表。
- 它没有局限和开放问题一节。我们 §9 的十个开放问题应保留。
- 附录约占 74% 篇幅、35 张表,适合实证论文;我们已有 58 页,附录不宜再大幅扩张。
