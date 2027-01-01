# 🏋️ Train RUA:训练方法、RL 设计与模型侧架构

开源 RUA 怎么训:监督从哪来、RL 配方有什么不同、用什么底座、哪些架构选择是训进权重里的。效率和运行时设计见 [Deploy RUA](../deploy_rua/README.md)。

这里的 RUA 指测试时由通用基础模型自己给出机器人动作,形式是文本位姿、工具调用或代码,在多轮闭环里每轮读新观测和执行回执。训练过的 RUA 从通用 VLM 出发做后训练,不是带专用动作头的 VLA。

数字除特别说明外都是各论文自报。各文的基准、harness 和硬件不同,只比数量级,别比小数点。日期是 2026 年 arXiv 首版日期。表中的「?」表示还没对照原文核实。

**目录**

1. 🧩 [方法分类](#s1)
2. 📚 [数据从哪来](#s2)
3. 🎯 [RL 设计](#s3)
4. 🧱 [底座与持续预训练](#s4)
5. 🧠 [模型侧架构](#s5)
6. ✅ [结论状态](#s6)
7. ❓ [开放问题与值得做的实验](#s7)
8. 🗂️ [训练过的 RUA 索引](#s8)
9. 📎 [更多训练过的工作](#s9)

各部分怎么连起来:通用 VLM(可选持续预训练)用五类监督之一做 SFT,或做 RL,或两者都做。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../assets/train_pipeline-dark.svg">
  <img alt="训练流程:通用 VLM 可选持续预训练,用五类监督来源之一做 SFT,或做 RL,或两者都做" src="../assets/train_pipeline-light.svg" width="100%">
</picture>

<a name="s1"></a>

## 1. 方法分类

每篇工作打两个 tag。**出口**说测试时动作从哪出,**方法**说模型或系统靠什么变好。一篇只打一个主方法 tag,按它最有特色的那一步,其余步骤写在条目里。

| 出口 | 测试时谁出动作 | 动作形式 |
| --- | --- | --- |
| 直接动作 | 通用模型每轮直接出 | 文本或 JSON 的位姿、增量、轨迹 |
| 工具与代码 | 通用模型写的代码或工具调用 | 调感知和运动原语 |
| 调度 VLA | agent 规划和监控,VLA 做接触 | VLA 当技能调用 |
| 离线程序或策略 | agent 离线写好的程序或训出的策略,测试时不调 agent | 程序或学到的策略 |

| 方法 | 监督或改进信号从哪来 | 改的是什么 |
| --- | --- | --- |
| 零训练 | 无,只改 harness | 提示、接口、工具 |
| 示教 SFT | 人类示教或仿真特权脚本 | 模型权重 |
| 蒸馏老师 | 前沿或开源 agent 的成功轨迹 | 模型权重 |
| 纯 RL | 仿真奖励,不用示教;可加课程或特权老师奖励 | 模型权重 |
| SFT 后接 RL | 先示教或蒸馏,再用仿真奖励 | 模型权重 |
| 持续预训练 | 大规模具身数据:真机轨迹、具身问答 | 模型权重 |
| 自我改进 | 跨回合的执行结果:仿真判定、真机复位、VLM 判定 | agent 之外的东西:技能库、记忆、harness、程序、仿真、下游策略 |

训练过的核心工作,按方法和出口:

| 方法 \ 出口 | 直接动作 | 工具与代码 |
| --- | --- | --- |
| 示教 SFT | Datum | Lento 1.0、PodeRUA |
| 蒸馏老师 | Second Nature | Guava、AuroRUA |
| 纯 RL | PEAR、PEAR-Go、Neso、Robota-PD | RUA-R1、η0-RL、PRIME |
| SFT 后接 RL | RoMA | CaPtain、Fast-RUA、PyRUA-Coder |
| 持续预训练 | SPAR、η0、Ora | |

训练过的模型全部落在前两个出口;调度 VLA 和离线程序只出现在零训练和自我改进里。自我改进的工作都不更新 agent 自身的权重。

<a name="s2"></a>

## 2. 数据从哪来

示教有三个来源:蒸馏前沿或开源 agent、仿真特权脚本、真机数据。12 月下旬起,[Datum](https://arxiv.org/abs/2612.35146) 和 [PodeRUA](https://arxiv.org/abs/2612.45377) 完全不调老师模型,RL 里的特权信息也只进奖励。

- **蒸馏老师 agent。** [Fast-RUA](https://arxiv.org/abs/2612.06021) 用 GPT-6 Astra 的 2,793 条成功轨迹;[PyRUA-Coder](https://arxiv.org/abs/2612.17172) 用 Astra 在 LIBERO 和 RoboDojo 上的成功轨迹;[AuroRUA](https://arxiv.org/abs/2612.31345) 用 GPT-6.1-Sol 约 2,800 条轨迹;[η0](https://arxiv.org/abs/2612.40976) 换成开源的 Kimi K3.1 Pro 当老师。[Guava](https://arxiv.org/abs/2606.18363) 让 GPT-5.4 在 4B 学生用的同一个 harness 里采了 2,268 条 MuJoCo 轨迹。每条轨迹都要调一次老师。
- **仿真特权脚本。** Datum 用仿真状态驱动的脚本,6 个技能覆盖 40 个 LIBERO 任务。PodeRUA 每个任务簇写一个代码引擎,用仿真真值填代码模板里的 2D 点和 3D 偏移。两者都不用人类示教和老师模型,数据量只取决于仿真跑多少次,人工成本转到写脚本上。
- **合成环境。** [RoMA](https://arxiv.org/abs/2611.41797) 让 coding agent 合成 5,000 个带自动 `check()` 的 SAPIEN 环境,在里面先 SFT 再 GRPO。[PRIME](https://arxiv.org/abs/2612.33800) 在 512 个程序化生成的 MuJoCo 环境里训练,环境由 coding agent 编写、人工审核。
- **真机数据。** [SPAR](https://arxiv.org/abs/2612.22941) 用约 50 万条真机轨迹做持续预训练。PodeRUA 的真机版按仿真里的同一方法把遥操作示教转成代码再训。
- **失败恢复。** PodeRUA 发现只训成功轨迹时,模型抓空后仍会去放置。它故意让抓取偏 3.5–5.5 cm,这一轮不计 loss 但留在上下文;去掉这类数据,RoboDojo 从 30.1% 降到 23.8%。Datum 加了注入错误后的恢复示例,[Lento 1.0](https://arxiv.org/abs/2612.18627) 保留从失败到恢复的转移,AuroRUA 从失败的根源轮次重跑。Guava 的 2,268 条轨迹里有 714 条是扰动分支,有它们时学生 87.1%,没有时 79.3%。

<a name="s3"></a>

## 3. RL 设计

RL 的骨架没变:一回合是多轮对话,组内算相对优势,整回合的 token 共享同一优势,全成或全败的组丢弃。变的是冷启动和奖励:接口和课程代替了示教,长度和特权老师进入奖励,算力降到 PEAR 的 1/4 到 1/17。

| 工作 | 冷启动 | 奖励 | 组与优势 | 上下文 | 算力 |
| --- | --- | --- | --- | --- | --- |
| [PEAR](https://arxiv.org/abs/2611.18562) | 课程:LIBERO 三套件 → 四套件 → RoboDojo | 二值 | 组内标准化(G ?) | 全历史,上限 256k | 约 5 万 H100 等效小时 |
| [Neso](https://arxiv.org/abs/2612.02557) | 树状课程,子任务学会后解锁父任务 | 可验证进度 | ? | 分阶段收紧,停滞即停 | 约 1,000 H100 等效小时(27B) |
| [PEAR-Go](https://arxiv.org/abs/2612.29072) | 原子任务,从示教中间状态起步 | 二值,超出每轮思考额度的部分打折 | G=8,丢弃全同组,无 KL | 推理时丢弃已完成子任务的思考和图像 | 3k B200 小时 |
| [Robota-PD](https://arxiv.org/abs/2612.46308) | 同族特权老师 | 只有老师成功时给对齐奖励,只有学生成功时加 Boost | GRPO token 均值,DAPO 动态采样 | ? | Lite 版 4.7k–6k+ GPU 小时 |
| [PRIME](https://arxiv.org/abs/2612.33800) | 代码接口,无课程 | 二值 | G=8,除以 std;REINFORCE 无裁剪、无 KL;每步 32 个混合组 | ? | 4 节点共 32 张 H100,100 步 |
| [RUA-R1](https://arxiv.org/abs/2612.41437) | harness 给起点,按通过率 0.10–0.85 做前沿采样 | 任务分 [0,1],未完成回合进度分封顶 0.5,超长截断扣 0.1 | G=8,均值中心化不除 std,解耦 TIS + IcePop | 动态压缩到 48k | 11,000 H100 小时 |
| [η0-RL](https://arxiv.org/abs/2612.45317) | 暂停通过率 0% 的任务,通过率维持在 50–60% | 二值加安全否决;组内多条成功时最多扣 0.10 长度分 | G=8,每次更新 64 个混合组,异步最多滞后 4 步 | 多次压缩 | 未给 |
| [CaPtain](https://arxiv.org/abs/2610.40799) | 约 2.6 万条合成轨迹 SFT | 成功 1,谎报完成 −0.3,预算耗尽 −0.1;物理 critic 逐请求分配功劳 | ? | ? | RL 1.3k + SFT 120 H100 小时 |
| [Fast-RUA](https://arxiv.org/abs/2612.06021) | Astra 短推理轨迹 SFT | 二值 | ? | ? | ? |
| [PyRUA-Coder](https://arxiv.org/abs/2612.17172) | Astra 轨迹做残差上下文蒸馏 | 二值 | GRPO + score centering | ? | 约 12,000 H100 等效小时 |
| [Datum](https://arxiv.org/abs/2612.35146) | 脚本示教 SFT | 二值 | G=8,每次更新 16 个混合组 | 只给当前观测 | SFT 37.5,合计 130.1 H100 等效小时 |
| [SPAR](https://arxiv.org/abs/2612.22941) | 持续预训练加联合 SFT | 二值终止加多阶段进度,进度首次创新高才给增量 | ? | ? | ? |
| [RoMA](https://arxiv.org/abs/2611.41797) | agent 解题轨迹 SFT | 二值,来自 `check()` | GRPO | ? | ? |
| [Ora](https://arxiv.org/abs/2612.49210) | 13.5k 小时 mid-training 加 agentic DAgger | 任务 verifier 分归一到 [0,1],文本不给奖励 | Dr. GRPO,G=16 | 1M token 窗口 | 240 张 H200 上 200 次更新 |

规律:

- **冷启动。** 直接对小模型做 RL 行不通。Datum 照 PEAR 的做法训 4B,1,952 次尝试只成功 4 次。现在的解法是 RL 之前先给信号:换接口(用代码代替位姿,见 [§5](#s5))、用课程,或做脚本示教 SFT。
- **少浪费 rollout。** [GoodRUA](https://arxiv.org/abs/2612.44628) 按布局分配 rollout,加上纠错式在线蒸馏,有信息的组从 17.9% 升到 51.0%。[RoboX](https://arxiv.org/abs/2612.46910) 的 scaffold 把全败组从 24.4%(Claude Code)降到 5.3%。
- **特权信息只进奖励。** Robota-PD 的老师、CaPtain 的物理 critic、Neso 的进度都用了仿真特权,测试时都不需要。
- **在线蒸馏对比在线 RL。** [Robo-MOPD](https://arxiv.org/abs/2611.30997) 的在线策略蒸馏在 LIBERO-10 上比在线 RL 高 13.0 点;[OPD 小规划器](https://arxiv.org/abs/2612.03077)比离线 SFT 高 7.75 点;AuroRUA 从失败轮次重跑的微调,在同一 SFT 起点下胜过 GRPO。[RoboLesson](https://arxiv.org/abs/2612.50057) 从同一个检查点出发,再做一轮参考程序数据的 SFT,在 32 张 H200 上 7 小时到 75/131;RL 在 64 张 H200 加 8 张 A100 上 23.4 小时只到 66/131。
- **分层 RL。** [Neso-Flash](https://arxiv.org/abs/2612.49170) 从 Neso-27B 出发,同一模型里 Thinker 派生不思考的 Actor。每次运动按进度增量给奖励,Thinker 按整次委派、Actor 按单次调用累计回报,轨迹级和角色级的组归一化优势相加,分叉轨迹在训练时共享一棵前缀树。它只在 LIBERO-Spatial 上训,没有做分层对扁平 RL 的消融。
- **把长度写进奖励。** PEAR-Go 只罚超出每轮额度的思考,每回合生成的 token 少 78%;[FlashRobo](https://arxiv.org/abs/2612.36461) 在 PEAR 上用长度感知奖励续训,每回合 token 降到 0.66 倍,成功率平均 +4.4 点;η0-RL 按 low / medium / xhigh 三档推理强度分组训练。

<a name="s4"></a>

## 4. 底座与持续预训练

- **底座。** 几乎都从 Qwen 出发:RL 路线默认用 27B(Qwen3.8),4B–9B(Qwen3.5)多走 SFT,PodeRUA 用 2B 的 RynnBrain。动了输出层的有 [JevBot](https://arxiv.org/abs/2612.38446)(线性头,按综述 2.1 的规范归 VLA)、[Unified-RUA](https://arxiv.org/abs/2612.16356)(保留 token)和 [Ora](https://arxiv.org/abs/2612.49210)(学到的动作码本);PyRUA-Coder 冻结了视觉编码器。
- **持续预训练的效果。** η0 的 CPT 比只做 SFT 多约 3 点;[MidRobo](https://arxiv.org/abs/2612.43021) 把 50 种本体的公开日志编译成 4.45B token 的代码做 mid-training 再 SFT,LIBERO 只多 1.5 点,RoboDojo 全量持平。SPAR 是唯一用大量真机轨迹做 CPT 的(两阶段具身 CPT,约 450 亿机器人与 VLM token)。在边界的 VLA 一侧,[Ora](https://arxiv.org/abs/2612.49210) 也从通用 VLM(Qwen3.5-9B)出发,但用 13.5k 小时机器人数据做 mid-training,其中约 96% 是真机双臂遥操作。RUA 一侧没有一篇复现 π1 主干消融那样的差距:专门训练的主干每小时长程成功 9.8 次,现成 Qwen3-VL 主干 3.4 次。

<a name="s5"></a>

## 5. 模型侧架构

动作怎么表达属于接口,但它决定 RL 能不能起步,所以放在训练这里讲。

**解码动作的七种形式**

| 形式 | 工作 |
| --- | --- |
| 文本位姿或增量 | PEAR、Datum、SPAR,以及 [WoRV-0](https://arxiv.org/abs/2612.47164) 的 Adaptive Keypose |
| JSON 工具调用 | RUA-R1、Fast-RUA、Robota-PD-Lite |
| 代码 | PRIME、η0-RL、CaPtain、PyRUA-Coder、Lento |
| 保留 token,一次出一段轨迹 | Unified-RUA(每次输出 0.4 秒的轨迹,LIBERO 95.4%) |
| 分类头,不生成文本 | JevBot(一次前向答 8 道选择题得出关键帧;按规范归 VLA) |
| 从隐状态读轨迹 | [PreMo](https://arxiv.org/abs/2612.47921)(一次 prefill 从冻结 VLM 读出 B 样条路径,轻量几何策略补细节;LIBERO +8.8 点,成功用时 −54%,摘要;按规范归 VLA) |
| 学出来的动作码本 | [Ora](https://arxiv.org/abs/2612.49210)(每 5 步动作编成 5 个 FSQ token,码本 4,096 个码,和文本交错在一条多轮 token 流里;没有动作专家、规划器或工具层) |

按综述 2.1 的规范,动作从模型自己的输出层出来的(前四种和学出来的码本)算 RUA;分类头和从隐状态读轨迹来自专门模块,归 VLA。

- **代码对比位姿。** 同一底座只换接口:PRIME 的底座用位姿只有 1.6%,用代码 19.0%,而且位姿接口下 RL 每步要约 400 分钟。
- **把几何交给 harness。** PodeRUA 的 2B 模型只出图像上的 2D 点和 3D 偏移(从看到的表面点到夹爪该去的接触点,比如杯口往下 3.5 cm),反投影和 IK 由 9 个确定性原语完成(约 230 行)。去掉偏移,RoboDojo 从 30.1% 降到 11.6%。也正是这种分工,让训练数据能用仿真真值生成。
- **代码历史当记忆。** PodeRUA 在代码会话里跨轮保留变量;去掉代码历史,RoboDojo 从 30.1% 降到 16.8%,记忆类任务从 52.7% 降到 23.3%。
- **思考:训得更短,或按需路由。** 每次决策的推理越来越短:PEAR 约 3.23k 思考 token → FlashRobo 中位数 454 → Fast-RUA 每次响应 100–300 token → Lento 不写显式思维链 → JevBot 不生成 token(按规范归 VLA)。PyRUA-Coder 用注释代替思考(token 少 18–45 倍)。Unified-RUA 88% 的轮次不思考,去掉思考路由只降 0.6 点。12 月有两个设计在同一模型里把思考和执行分开。Neso-Flash 的 Thinker 派生不思考的 Actor:LIBERO 上动作吞吐 4.17 倍,每个动作 token 164.86 对 789.64。[Second Nature](https://arxiv.org/abs/2612.47702) 用自己思考模式的成功回合训一个 LoRA 习惯模式(r=64),再以思考模式为老师做在线蒸馏;本体感觉监视器发现回退、振荡或夹爪重新张开时切回思考。留出初始状态的 LIBERO 上,习惯模式 84.7%,全程思考 83.7%,回合中位用时从 162.9 秒降到 10.8 秒;反事实新目标上 33.5% 对 48.0%,因为强习惯会压过新目标。
- **Ora 的位置。** Ora 保留了 RUA 的多轮对话和文本推理,动作是学到的码本 token,但从模型自己的输出层出来,按综述 2.1 的规范归 RUA。它是后训练 RUA 里最接近动作原生主干的(13.5k 小时真机数据 mid-training),也最快:每步 58.1 ms;但 RoboDojo-RC 真机任务 53.5%,GPT-6.2 Astra 加 Codex 97.3%。

<a name="s6"></a>

## 6. 结论状态

| 说法 | 状态 | 关键证据 |
| --- | --- | --- |
| 开源后训练能接近前沿模型 | 部分成立 | 真机短任务上 RUA-R1 与同 harness 的 Astra 持平(41/50 对 40/50),LIBERO 系列上多个模型超过 Astra 的零样本成绩;但同 harness 的仿真 9 基准均值仍差约 17 点,RoboDojo 差距更大,而且 LIBERO 上的高分多是在该基准上训练得来的 |
| 机器人训练不损通用能力 | 部分成立 | 纯 RL 多次复现不掉分:PEAR 九个基准无可测下降,η0-RL 7 个基准 74.17→75.44,RUA-R1 81.82→81.96,PRIME 9 个基准差异都在 2.3 点内;SFT 路线会掉:Datum RL 后 70.4→67.9(ERQA 50.0→46.5),Fast-RUA ERQA 68.5→64.3,SPAR 只训动作时指点 −44.4 点 |
| 文本动作换任务更鲁棒 | 部分成立 | LIBERO-Pro 换任务子项上 η0 达到 81.0%,三个 VLA 的已发表成绩是 0.0–0.8%,但 η0 每个变体只跑 5 次;[WAM Beats VLA](https://arxiv.org/abs/2612.41454) 在同数据的受控对比里显示,视频监督本身也能带来鲁棒性,文本动作的贡献仍和数据、训练目标混在一起 |
| 推理在控制中起作用 | 未确立 | SPAR 开思考反而略差(LIBERO 99.15%、LIBERO-Pro 78.11%);JevBot(按规范归 VLA)完全不生成文本也能在 RLBench 上工作;Unified-RUA 去掉思考路由只降 0.6 点 |

<a name="s7"></a>

## 7. 开放问题与值得做的实验

> **1. 文本动作本身有没有好处?**
>
> 同底座、同数据,比较文本动作和连续动作头的换任务鲁棒性和通用能力,参照 WAM Beats VLA 的受控设计;换主干时固定视觉编码器。

> **2. 留出任务上的泛化。**
>
> 固定一组从未用于开发或训练的任务,报每次成功的成本和置信区间。RoboDojo 新规则和 PRIME 的全留出评测可以作起点;目前只有 PRIME 和 RoMA 做了全留出评测。

> **3. 推理有没有被动作用上?**
>
> 在需要先推出计划的任务上,同 token 预算下比较思考开和关;把推理里的目标物改掉,看动作是否跟着变。

> **4. 给 RUA 一个动作原生主干。**
>
> 在后训练 RUA 上重做 π1 的主干消融,机器人样本数对齐,底座可以用 FAR-1、ORIGIN-0 这类动作中心模型。

> **5. 更便宜的监督。**
>
> 特权脚本(Datum、PodeRUA)和合成环境(RoMA、PRIME)免去了老师调用;还缺在相同数据预算、留出任务上和老师蒸馏的对比。

<a name="s8"></a>

## 8. 训练过的 RUA 索引

核心训练工作,按时间排序。机构名为简称;「权重」指截至 2026-12-31 是否放出检查点。

| 工作 | 时间 | 机构 | 底座 | 出口 | 方法 | 一句话 | 权重 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [Guava](https://arxiv.org/abs/2606.18363) | 06-16 | UMD、UIUC、Amazon FAR 等 | Qwen3.5-4B | 工具与代码 | 蒸馏老师 | 经同一个 harness 把 GPT-5.4 蒸馏进 4B;自建基准 22.2→87.1%(老师 90.4%),每次调用 0.587 秒 | 有 |
| [CaPtain](https://arxiv.org/abs/2610.40799) | 10-29 | CUHK MMLab | Qwen3.5-4B | 工具与代码 | SFT 后接 RL | 物理 critic 逐请求分配功劳;留出 LIBERO 0→73.8% | 有 |
| [PEAR](https://arxiv.org/abs/2611.18562) | 11-13 | MIT、UC Berkeley、Inco AI | Qwen3.8-27B | 直接动作 | 纯 RL | 首个无示教仿真 RL;LIBERO 1.6→74.4%,真机 YAM 18/30 | 未确认 |
| [RoMA](https://arxiv.org/abs/2611.41797) | 11-30 | NTU MMLab(?) | Qwen3.8-27B | 直接动作(?) | SFT 后接 RL | agent 合成环境;环境从 100 增到 5,000,LIBERO-Pro 11.07→56.07% | 有 |
| [Neso](https://arxiv.org/abs/2612.02557) | 12-01 | MolinX | Qwen3.8-27B、4B | 直接动作 | 纯 RL | 树状课程 RL,再蒸馏到 4B;LIBERO-Spatial 0.2→70.6% | 有 |
| [Fast-RUA](https://arxiv.org/abs/2612.06021) | 12-03 | RobotEra、清华等 | Qwen 27B | 工具与代码 | SFT 后接 RL | 前沿轨迹压成短推理再 RL;LIBERO 88.76%,每轮不到 1 秒 | 有 |
| [PyRUA-Coder](https://arxiv.org/abs/2612.17172) | 12-10 | 北大、Impossible Inc. | Qwen3.8-27B | 工具与代码 | SFT 后接 RL | 用注释代替思考;token 少 18–45 倍,RoboTwin 2.0 57.1% | 未见 |
| [Lento 1.0](https://arxiv.org/abs/2612.18627) | 12-11 | 清华、RLinf | Qwen3.8-27B | 工具与代码 | 示教 SFT | 最小完备接口,只做 SFT;LIBERO 84.87%,真机 FR3 33/40(Astra 39/40) | 有 |
| [SPAR](https://arxiv.org/abs/2612.22941) | 12-14 | 美团 | Qwen3.5-9B | 直接动作 | 持续预训练 | 约 50 万条真机轨迹 CPT;LIBERO 99.55%,仿真每步 92 ms | 有 |
| [PEAR-Go](https://arxiv.org/abs/2612.29072) | 12-17 | NUS | Qwen3.8-27B | 直接动作 | 纯 RL | 原子任务加思考额度奖励;LIBERO 76.5%,token 少 78% | 有 |
| [AuroRUA](https://arxiv.org/abs/2612.31345) | 12-18 | NTU S-Lab、ACE Robotics | Qwen3.8-27B | 工具与代码 | 蒸馏老师 | 从失败根源轮次重跑的反思微调;LIBERO-PRO 80.9%,每次响应 3.1 秒 | 有 |
| [Datum](https://arxiv.org/abs/2612.35146) | 12-21 | 港大、北大、NTU、中山大学 | Qwen3.5-4B | 直接动作 | 示教 SFT | 小模型只用仿真脚本示教;LIBERO 只做 SFT 74.3%,加 RL 80.6% | 有 |
| [PRIME](https://arxiv.org/abs/2612.33800) | 12-21 | UMass Amherst 等 | Qwen3.8-27B | 工具与代码 | 纯 RL | 512 个程序化环境里 RL,基准全部留出;LIBERO 19.0→56.5% | 未见 |
| [RUA-R1](https://arxiv.org/abs/2612.41437) | 12-24 | 清华、RLinf | Qwen3.8-27B | 工具与代码 | 纯 RL | 7 个仿真器联合 RL;真机 41/50,Astra 40/50 | 有 |
| [η0](https://arxiv.org/abs/2612.40976) | 12-24 | 复旦 OpenMOSS | Qwen3.8-27B Base | 直接动作 | 持续预训练 | 具身 CPT 后蒸馏开源老师;LIBERO 88.5%,超过老师 Kimi 的 64.0% | 未见 |
| [η0-RL](https://arxiv.org/abs/2612.45317) | 12-28 | OpenMOSS | Qwen3.8-27B | 工具与代码 | 纯 RL | 在五种 coding harness 里做 RLVR;438 个任务 11.2→79.3% | 未见 |
| [PodeRUA](https://arxiv.org/abs/2612.45377) | 12-28 | 密歇根州立大学、Cisco、IBM Research | RynnBrain1.1-2B | 工具与代码 | 示教 SFT | 仿真真值写代码示教,不调前沿模型;LIBERO 90.2%,RoboDojo 30.08% | 未见 |
| [Robota-PD](https://arxiv.org/abs/2612.46308) | 12-29 | NVIDIA | Qwen3.8-27B | 直接动作 | 纯 RL | 特权老师只进奖励;Lite 版 LIBERO 四套件 71.3% | 未见 |
| [Second Nature](https://arxiv.org/abs/2612.47702) | 12-30 | 智元、浙大、清华、北大等 | Qwen3.8-27B-PEAR + LoRA | 直接动作 | 蒸馏老师 | 把自己的思考模式蒸馏成不推理的习惯模式;LIBERO 84.7% 对 83.7%,快 15 倍 | 未放 |
| [Ora](https://arxiv.org/abs/2612.49210) | 12-30 | Amazon FAR、UC Berkeley、CMU | Qwen3.5-9B | 直接动作 | 持续预训练 | 13.5k 小时真机数据 mid-training,动作是学到的码本 token;单步 58.1 ms,RoboDojo-RC 真机 53.5%(Astra 加 Codex 97.3%) | 有 |

<a name="s9"></a>

## 9. 更多训练过的工作

一行一条,组内按时间从新到旧。

**示教 SFT**

- [TaskJev](https://arxiv.org/abs/2612.50648) · 12-31 · 调度 VLA · 用现有操作数据训一个流式 verifier,取代周期性 VLM 查询;Piper 真机成功率相对 +58.3%(摘要)
- [RoboLesson](https://arxiv.org/abs/2612.50057) · 12-31 · 工具与代码 · 自动课程闭环:诊断弱点、生成场景、用特权参考程序出数据、SFT、重新评测;自建 131 个任务上 Qwen3.6-35B 三轮 16.79→64.12%,仅仿真
- [PreMo](https://arxiv.org/abs/2612.47921) · 12-30 · 直接动作 · 从冻结 VLM 的隐状态读出 B 样条轨迹;LIBERO 比同底座的文本 agent +8.8 点,真机 4 个任务 93.3%(摘要);按规范归 VLA
- [WoRV-0](https://arxiv.org/abs/2612.47164) · 12-29 · 直接动作 · 用 26K 条带记忆标注的行为树专家示教;RoboMME 93.1%,但三个评测域都在训练数据里
- [S²Ctrl](https://arxiv.org/abs/2612.45130) · 12-28 · 调度 VLA · VLM 异步前瞻,由 1.71M 参数的模块决定是否引导 VLA;π0.5 平均 +3.31 点
- [Talk2Switch / SHINE](https://arxiv.org/abs/2612.37610) · 12-22 · 调度 VLA · 用语音改任务,不重置环境,由 agent 指挥微调过的 π0.5;LIBERO-Goal-Switch 指令成功率 +63.83 点
- [Emerge-Harness](https://arxiv.org/abs/2612.22178) · 12-14 · 调度 VLA · 每个技能一个 LoRA VLA 专家,冻结的 GPT-6.1 Sol 调度;真机 96/100,π0.5 87/100
- [Unified-RUA](https://arxiv.org/abs/2612.16356) · 12-10 · 直接动作 · 用保留 token 一次输出 0.4 秒的轨迹;LIBERO 95.4%
- [MIRA](https://arxiv.org/abs/2612.08595) · 12-05 · 调度 VLA · S1 预测进度并触发审议,S2 是微调过的 4B;RoboCasa365 45.5%,π0.5 16.9%
- [Genie Master-Harness](https://arxiv.org/abs/2612.06958) · 12-04 · 调度 VLA · Codex 调度可被引导的 π0.5 微调策略;真机 6 个任务 78.67%,双系统基线 38.83%

**蒸馏老师**

- [LazyRUA](https://arxiv.org/abs/2612.42814) · 12-26 · 工具与代码 · 把冻结规划器蒸馏进 14.6 万参数的续接控制器;规划调用 −26.3%
- [NetScribe](https://arxiv.org/abs/2612.40615) · 12-23 · 离线程序或策略 · VLM 一次写出策略网络的权重,监督来自验证过的专家网络;未见任务 18.5%(微调 π0.5 为 5.5%),仅仿真
- [OPD 小规划器](https://arxiv.org/abs/2612.03077) · 12-02 · 调度 VLA · 4B 规划器在线蒸馏开源 27B 老师,底层调冻结的 VLA;LIBERO-Pro 65.1%
- [Robo-MOPD](https://arxiv.org/abs/2611.30997) · 11-23 · 工具与代码 · 9B 做多老师在线策略蒸馏;LIBERO-PRO 72.9%

**纯 RL**

- [Neso-Flash](https://arxiv.org/abs/2612.49170) · 12-30 · 直接动作 · 同一个 27B 模型兼任 Thinker 和 Actor,从 Neso-27B 出发、只在 LIBERO-Spatial 上做分层 RL;动作吞吐 4.17 倍,9 个 LIBERO 变体平均 54.3% 对 Neso 的 50.2%,无消融
- [RoboX](https://arxiv.org/abs/2612.46910) · 12-29 · 直接动作 · 主体是冻结 Astra 用的 scaffold;RL 只训了一个 125B 的 MoE,未见类别任务 36.8→44.1%
- [FlashRobo](https://arxiv.org/abs/2612.36461) · 12-22 · 直接动作 · 在 PEAR 上用长度感知奖励续训;每回合 token 降到 0.66 倍,成功率平均 +4.4 点
- [Fast Monitor, Slow Agent](https://arxiv.org/abs/2612.26338) · 12-16 · 工具与代码 · 用 GRPO 训分阶段监测器,决定何时打断代码策略;离线召回 19.82→96.40%
- [Phycoder](https://arxiv.org/abs/2612.15470) · 12-09 · 工具与代码 · 写 6 自由度运动块代码,按状态对齐分配逐轮功劳;LIBERO 75.0%
- [InSync](https://arxiv.org/abs/2612.04415) · 12-01 · 调度 VLA · world-state verifier 在执行前后各给一次奖励;训练效率最多是 GRPO 的 4.5 倍(摘要)

**SFT 后接 RL**

- [GoodRUA](https://arxiv.org/abs/2612.44628) · 12-28 · 工具与代码 · 从 Fast-RUA 的 SFT 起点出发,同 RL 步数下 LIBERO 98.50%
- [JevBot](https://arxiv.org/abs/2612.38446) · 12-23 · 直接动作 · 一次前向答 8 道选择题得出关键帧,不生成文本;真机抓起并保持 100/120,无对照;按规范归 VLA
- [Native-RUA](https://arxiv.org/abs/2612.28879) · 12-17 · 工具与代码 · 先 CPT,再把示教转成代码加多老师 SFT,最后 GRPO;每个基准单独一个模型,RoboDojo 51.3%
- [TurboRUA](https://arxiv.org/abs/2612.21840) · 12-14 · 直接动作 · 不用外部工具,奖励是进度加效率;LIBERO 74.7%
- [FlashRUA](https://arxiv.org/abs/2612.13580) · 12-08 · 直接动作 · 主体是冻结模型加动作队列;只在 Hanoi 上训了 7B,留出布局 0→83.3%
- [RoboHarness-RL](https://arxiv.org/abs/2611.32016) · 11-24 · 工具与代码 · 9B 先学老师的成功轨迹,再做多轮 RL;LIBERO-Pro 57.8→73.3%
- [EmbodyAgent](https://arxiv.org/abs/2611.26196) · 11-19 · 工具与代码 · 9B 写 Python 控制 7 维末端,运行错误要扣分;留出状态 0→14→84/100
- [AgenticRoboRL](https://arxiv.org/abs/2610.28589) · 10-20 · 调度 VLA · 跨 harness 后训练 9B 规划器;LIBERO-PRO 18.1→71.0%

**持续预训练**

- [MidRobo](https://arxiv.org/abs/2612.43021) · 12-26 · 工具与代码 · 把 50 种本体的公开日志编译成 4.45B token 的代码,用来做 mid-training
- [Kairos 3.2](https://arxiv.org/abs/2612.00978) · 12-01 · 调度 VLA · 可被 agent 引导的 WAM,20 万小时预训练;agent 每回合 1.09 次调用

---

与 RUA 综述同步维护([镜像](../rua_survey/RUA_Survey.md),同步于 2027-01-01,综述 rev 214)。标「摘要」的条目,数字只来自摘要。欢迎用 PR 更正和补充。
