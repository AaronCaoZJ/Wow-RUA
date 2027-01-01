# ⚡ Deploy RUA:效率设计与运行时架构

RUA 怎么快到能在机器人上跑:一次模型调用要多久,一回合要调几次,运行时怎么安排才不让机器人等模型。训练方法和模型侧架构见 [Train RUA](../train_rua/README.md)。

速度取决于两件事:单次调用多快,一回合调几次。开源小模型单次调用已到 58 ms 到 1 秒;按一回合的模型总时间算,2B 的 PodeRUA 已少于未加速的 π0.5(0.6 对 4.1 秒)。工程手段已把机器人的空等和被打断后的响应压到百毫秒级。但前沿模型每次调用多在 5–45 秒,慢的超过 2 分钟。不暂停仿真时,在环 RUA 做动态任务接近 0;能做动态任务的方案,都把 agent 移出了快环路。

数字除特别说明外都是各论文自报;硬件和口径不同,只比数量级。日期是 2026 年 arXiv 首版日期。

**目录**

1. ⏱️ [延迟的四种口径](#d1)
2. 📊 [延迟一览](#d2)
3. 🏎️ [让单次调用更快](#d3)
4. 🔁 [让一回合少调几次](#d4)
5. ⚙️ [运行时架构](#d5)
6. 🏃 [实时与动态任务](#d6)
7. ✅ [结论状态](#d7)
8. ❓ [开放问题与值得做的实验](#d8)

运行时怎么分层:慢的 agent 环路做决策,下面的快环路执行和监视,有的系统干脆把 agent 移出环路。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../assets/runtime-dark.svg">
  <img alt="运行时:慢的 agent 环路,下面的快控制环路和监视环路,以及 agent 离线写程序或训策略的路径" src="../assets/runtime-light.svg" width="100%">
</picture>

<a name="d1"></a>

## 1. 延迟的四种口径

各论文报的是四种不同的量,互相不能直接比:

| 口径 | 算的是什么 | 例子 |
| --- | --- | --- |
| 单次推理时间 | 一次前向生成,只算模型 | [SPAR](https://arxiv.org/abs/2612.22941):仿真每步 92 ms |
| 触发到发出指令 | 从一个事件(新帧、打断)到指令离开 agent | [LiveRUA](https://arxiv.org/abs/2612.34811):从触发到刹车 156.8 ms |
| 监视频率 | 监视器多久看一次场景 | [OmniRUA](https://arxiv.org/abs/2612.45239):监视 27–35 Hz |
| 整回合墙钟 | 整个回合,含机械臂运动和等待 | [RUA-R1](https://arxiv.org/abs/2612.41437):真机计时任务平均 64.9 秒,Astra 232.0 秒 |

SPAR 说明了只看第一种为什么不够:每步 92 ms,但每个路点后都要等控制器到位;真机上一步要 268–349 ms。

<a name="d2"></a>

## 2. 延迟一览

单步延迟,从慢到快。前沿模型、Cosmos3-Nano 和 π0.5 由 [Astranomy](https://research.nvidia.com/labs/srl/projects/astranomy/) 实测,其余为作者自报。

| 系统 | 类别 | 单步延迟 | 口径 |
| --- | --- | --- | --- |
| GPT-6 Astra 直接控制 | 冻结前沿模型 | 18.56 秒 | 每次推理调用,Astranomy 在 RoboLab-120 上测 |
| GPT-6 Astra 加 Codex | 冻结前沿模型 | 13.37 秒 | 每次推理调用,Astranomy 测 |
| [PyRUA-Coder](https://arxiv.org/abs/2612.17172) 27B | 训练过的开源 RUA | 约 1 秒 | 每轮,作者自报 |
| [Lento 1.0](https://arxiv.org/abs/2612.18627) 27B | 训练过的开源 RUA | 0.89 秒 | 真机端到端,不含网络 |
| [CaPtain](https://arxiv.org/abs/2610.40799) 4B | 训练过的开源 RUA | 0.76 秒 | 每轮,两张消费级显卡,4 比特量化 |
| Cosmos3-Nano | 机器人基础模型(WAM) | 0.714 秒 | 每次调用,Astranomy 测 |
| [Guava](https://arxiv.org/abs/2606.18363) 4B | 训练过的开源 RUA | 0.587 秒 | 每次调用,单张 RTX 5090;老师 GPT-5.4 走 API 要 4.168 秒 |
| [PodeRUA](https://arxiv.org/abs/2612.45377) 2B | 训练过的开源 RUA | 0.22 秒 | 每轮,单张 A6000;裁词表、8 位权重、模板投机解码,未加速时 1.17 秒 |
| [Unified-RUA](https://arxiv.org/abs/2612.16356) 4B | 训练过的开源 RUA | 0.204 秒 | 每段平均;直接出动作的轮次中位 95 ms |
| [SPAR](https://arxiv.org/abs/2612.22941) 9B | 训练过的开源 RUA | 92 ms | 仿真两路相机,单张 RTX 5090D |
| [Ora](https://arxiv.org/abs/2612.49210) 9B | 训练过的开源 RUA | 58.1 ms | 单步动作延迟中位数,B200 FP4 |
| [π0.5](https://arxiv.org/abs/2504.16054) | 机器人基础模型(VLA) | 47 ms | 每次调用,Astranomy 测 |
| [π0.5 60 Hz 版](https://arxiv.org/abs/2612.42549) | 机器人基础模型(VLA) | 9.64 ms | 每次调用 P50,RTX 5090 |

训练过的开源 RUA 每步 58 ms 到 1 秒。最快的 Ora 动作是学到的码本 token,和文本推理在同一条流里,比加速后的 π0.5 慢约 6 倍;其余 0.09–1 秒,差一到两个数量级。

<a name="d3"></a>

## 3. 让单次调用更快

- **推理更短。** PEAR 每次决策约 3.23k 思考 token → [FlashRobo](https://arxiv.org/abs/2612.36461) 中位数 454 → [Fast-RUA](https://arxiv.org/abs/2612.06021) 每次响应 100–300 token → Lento 不写显式思维链 → [JevBot](https://arxiv.org/abs/2612.38446) 不生成 token(按[综述 2.1](../rua_survey/RUA_Survey.md#b34004) 的规范它归 VLA)。这些是怎么训出来的,见 [Train RUA §5](../train_rua/README.md#s5)。
- **按需思考。** Unified-RUA 88% 的轮次不思考;[η0-RL](https://arxiv.org/abs/2612.45317) 按 low / medium / xhigh 三档推理强度分组训练;[PEAR-Go](https://arxiv.org/abs/2612.29072) 给每轮设思考额度。
- **解码加速。** PodeRUA 在单张 A6000 上把每轮从 1.17 秒压到 0.22 秒,LIBERO-PRO 成功率保持在 58.3–58.6%,分三步:
  1. 输出层只留训练用到的 32,842 行(原 248,320 行):0.96 秒。
  2. 8 位权重:0.66 秒。
  3. 用代码模板规则和训练数据的 n-gram 表在 CPU 上起草,再做投机解码验证:0.22 秒。每次前向平均确认 8.6 个 token,模型自己写的只占 12%,主要是坐标数字。
- **量化。** CaPtain 用 4 比特量化,两张消费级显卡每轮 0.76 秒。Ora 在 RTX PRO 6000 上从 BF16 的 145.7 ms 降到 NVFP4 的 107.9 ms;BF16 和 FP8 在它的仿真套件上分别是 72.6% 和 69.0%。
- **用草稿模型做投机解码。** Ora 用六层、约 1.5B 的 DFlash2 草稿模型,H200 FP8 上文本吞吐从 192 提到 775 tok/s。用 SGLang 服务(真机上用 TensorRT):B200 FP4 每步 58.1 ms,H200 FP8 80.5 ms。
- **蒸馏到本地。** Guava 的 4B 学生在单张 RTX 5090 上每次调用 0.587 秒,老师 GPT-5.4 走 API 要 4.168 秒。每回合调用次数相近(9.60 对 10.10),所以每回合请求时间从 42.10 秒降到 5.64 秒,生成的 token 少 66.7%。
- **删掉机器人用不到的部分。** [WoI-RUA](https://arxiv.org/abs/2612.51082) 记录冻结模型写机器人代码时选中了哪些 MoE 专家,不重训,直接删掉少用的。DeepSeek V4.1 Flash 删掉 2/3 专家后,RoboTwin 500 回合 57.6%→56.0%,GPU 显存从 140 GB 降到 51 GB(只算权重)。RTX PRO 6000 上每秒 86.9 token、每回合 181 秒,按层卸载时每秒 24.2 token、662 秒;RTX 5090 加专家缓存时每秒 59.9 token、274 秒。选专家和测试用的是同一批 50 个任务,只换了种子。
- **专用硬件。** [RUAcc-3D](https://arxiv.org/abs/2612.11103) 用专用芯片,每次成功从约 160 分钟降到不到 3 分钟(芯片是架构仿真)。

<a name="d4"></a>

## 4. 让一回合少调几次

每回合模型时间 = 单次调用时间 × 每回合调用次数。

- **每回合模型时间。** PodeRUA 一个成功回合约调用 3 次,模型时间共 0.6 秒。同一张 A6000 上,π0.5 每次 0.155 秒、调 26.7 次,共 4.1 秒;[Fast-WAM](https://arxiv.org/abs/2603.16666) 2.1 秒。这只算模型时间,不含机械臂执行。对比的 π0.5 没有加速:按 60 Hz 版每次 9.64 ms 粗算,26.7 次约 0.26 秒(GPU 不同,只看数量级)。
- **一轮多个动作。** RUA-R1 每轮最多 4 个动作,LIBERO-PRO 比每轮单动作高 5.5 点。FlashRobo 自述「一次决策只出一个位姿」,推理频率和控制频率仍然绑在一起。[EVA](https://arxiv.org/abs/2612.09399) 每轮出多个路点:69→82%。
- **让程序在两次调用之间自己纠错。** [Robo-Pi](https://arxiv.org/abs/2612.38661) 里,能在调用之间自己纠错的程序让 Astra 的动作序列多 40.1%,调用少 7.4%。[PyRUA-Lean](https://arxiv.org/abs/2610.01939) 在单元内检查重试:+8.6 点,输入 token −65%。[RUIBench](https://arxiv.org/abs/2611.31115):程序形式在仿真里领先 23 点,真机上反而落后。
- **动作分块。** [GPT-Policy](https://arxiv.org/abs/2609.19138):有动作分块时成功率 70%、每回合 43.5 次决策、9.40 分钟;没有分块时 30%、81.4 次、16.69 分钟。[Embo-Harness](https://arxiv.org/abs/2611.31201):加上短动作序列工具,成功率 83.3→90.0%,harness 用时 14.6→10.5 分钟。
- **少审查。** [FastHarness](https://arxiv.org/abs/2610.31427) 用跨回合的阶段记忆决定 Astra 何时审查冻结的 π0.5:每回合 token 1.83M→0.93M,回合用时 85.5→52.0 分钟(仿真,RoboDojo 4 个任务)。[SenseNova-RoboRSI](https://arxiv.org/abs/2610.22471) 从逐步审阅改成每 4 步一次:token −63.5%,成功率 23.61→25.83%。[TaskJev](https://arxiv.org/abs/2612.50648) 用训出来的流式 verifier 取代周期性 VLM 查询,历史变长时打分延迟基本不变(摘要)。
- **把动作交给策略。** [EBench](https://arxiv.org/abs/2610.35832) 里,Astra 把动作交给 π0.5 后,每回合调用从 42.6 次降到 23.7 次,每次成功的成本从 16.82 美元降到 4.99 美元,成功率 46.7%→53.0%。[Spotter](https://arxiv.org/abs/2609.36808) 把角色反过来:VLA 主导,VLM 只在出错时被调用,先由本地 Qwen 判官筛查(判官调用 −37%,token −66%,成功率 −2.0 点);同为 56% 成功率时,成功回合用 72 秒,VLM 主导的方案要 155 秒。
- **把思考和执行分开。** [Neso-Flash](https://arxiv.org/abs/2612.49170):同一模型里 Thinker 派生不思考的 Actor;LIBERO 上每秒执行 0.641 个动作,原来 0.154 个;每个动作 164.86 个 token,原来 789.64 个;成功回合去掉仿真时间后 147.8 秒,原来 321.9 秒。[Second Nature](https://arxiv.org/abs/2612.47702):LoRA 习惯模式不推理直接出动作,发现失败迹象时切回思考;每轮 13.6→1.1 秒,回合中位用时 162.9→10.8 秒,真机每轮延迟 25.1→5.3 秒。
- **路由思考和调用。** [Unified-RUA](https://arxiv.org/abs/2612.16356):去掉思考路由只降 0.6 点。[E5prit](https://arxiv.org/abs/2612.43366):离线演化后,只有 1.8% 的回合调 LLM。[Kairos 3.2](https://arxiv.org/abs/2612.00978):可被 agent 引导的 WAM,每回合只要 1.09 次 agent 调用。[LazyRUA](https://arxiv.org/abs/2612.42814) 把规划器蒸馏进 14.6 万参数的续接控制器:规划调用 −26.3%。
- **少调用的代价。** [ReCaP](https://arxiv.org/abs/2612.17848):按需调用时 62%,同一模型每步都调时 83%。
- **上下文预算。** [SKIM](https://arxiv.org/abs/2612.39037) 按通道挑记录:LIBERO-10 token −53.0%。[InfiniRUA](https://arxiv.org/abs/2612.32891) 在后台异步压缩历史,10 小时会话吞吐每小时 7.40 个任务,扁平历史 8.30;分层历史 56/80,扁平历史 49/80(p = 0.21)。

<a name="d5"></a>

## 5. 运行时架构

### 让思考和动作重叠

- [AsyncRUA](https://arxiv.org/abs/2612.35234) 执行当前指令时就投机预测下一条:每次衔接的空等 170.5 → 8.0 ms,整回合快 1.28–1.45 倍,成功率持平(冻结 SPAR-9B,仿真)。
- [SpecRUA](https://arxiv.org/abs/2612.14929) 投机执行:延迟最多 −19%。
- [ACAP](https://arxiv.org/abs/2611.31205) 把一台机器人拆成多个常驻的编码 agent,按控制组异步推理,由主 agent 调度或接管。真机 25 个设置上,按任务平衡的用时从 19.04 分钟降到 13.67 分钟(对单 agent −28.2%)。推理总时长反而多了 4.95–6.29 分钟;省下的时间来自推理与执行重叠(8.17–9.51 分钟),多臂同时动只省 0.14–0.18 分钟。
- [Robodive](https://robodives.github.io/) 用 SSE 流式下发末端相位,三个时钟全双工运行(规划 0.4–1.3 Hz,跟踪 5–30 Hz,轨迹 50–100 Hz)。libero_spatial 上 10 次的消融里,逐步调用 4/10、每回合 55.03 秒;半双工 10/10、5.97 秒,只调一次模型(仓库报告,README 另一张表的数字对不上)。
- [StreamRUA](https://arxiv.org/abs/2612.26902) 逐行流式输出 DSL,执行前用实时 3D 轨迹校验:LIBERO-PRO 80 个任务 63.8%,每回合 25.7 秒。
- [StreamingRUA](https://arxiv.org/abs/2612.37232)(理论):边动边等 LLM,运动会耗掉后续请求的可达性;接球任务晚转 10 ms,成功率 +12.34 点(仿真)。
- [DuoRUA](https://arxiv.org/abs/2612.46803) 先说出下一步,边说边听边动;首选出错时,按时成功 44.0%→67.8%(仿真,合成语音)。

### 监视、打断、刹车

- [LiveRUA](https://arxiv.org/abs/2612.34811) 用 2 Hz 监视器加 20–30 Hz 软刹车,包住冻结的规划器。真机 3 个任务 × 30 次:中断全部成功,0 误停,触发 156.8 ms。只测刹车,不测任务完成。
- [OmniRUA](https://arxiv.org/abs/2612.45239) 把监视、语音打断和规划放进一个模型:监视 27–35 Hz,停臂指令 57–85 ms(不含图像采集和刹车)。Piper 上 6 个任务 167/180,无对照。
- [Glancer](https://arxiv.org/abs/2612.24607) 微调一个 4B 在线判官,每次 29 ms:动态任务 41/50,Astra 周期检查 0/50。
- [Fast Monitor, Slow Agent](https://arxiv.org/abs/2612.26338) 用 GRPO 训分阶段监测器,决定何时打断代码策略:离线召回 19.82→96.40%。
- [RoC](https://arxiv.org/abs/2611.26341) 只在任务状态监视器要求时才唤起 agent:RMBench +24.0 点。
- [ForceHarness](https://arxiv.org/abs/2611.21099) 把力控闭环放在模型下面(Polymetis 1 kHz,保护层 50 Hz,harness 中位 14.9 Hz),原语在接触事件发生时结束、不按时钟,所以几秒一次的决策也够用。在没有腕部力传感器的 Franka FR3 上,Astra 在 6 个任务上从 2/60 提到 54/60。

### 把 agent 移出快环路

- [TSAF](https://arxiv.org/abs/2612.32909) 在冻结的仿真里让前沿 agent 示教,再蒸馏成视觉运动策略。真机 3 个动态任务各 20 次:75% / 65% / 45%;同一 agent 直接实时控制:0%。
- [Cléo](https://arxiv.org/abs/2612.07934):agent 建仿真、造数据、训 π0.5;学生每次成功抓取推理约 0.3 秒(Astra 直接控制 74 秒)。
- [Code-Guided Policy Learning](https://arxiv.org/abs/2612.46251):程序老师在线蒸馏出 3.1–4.5M 参数的 20 Hz 学生;真机挂杯 15/15。
- [Coding Agents as Task Compilers](https://arxiv.org/abs/2612.40577) 把任务编译成冻结专家:Minecraft 每个动作 0.38 秒(Astra 直接玩 3.7–4.4 秒)。
- 程序优先、覆盖不到才调模型:[SEEK](https://arxiv.org/abs/2611.33915) 和 [Instant-RUA](https://arxiv.org/abs/2612.46283)(把成功执行编译成程序,回访时按接触点对齐复用;6 个套件 82.6→95.9%)。[COAP](https://arxiv.org/abs/2610.12369) 把决策全写成代码并跨任务共享库,测试时不调模型:RoboDojo 42 个任务 70.24%。

### agent 调度 VLA

- [Harness VLA](https://arxiv.org/abs/2607.08448) 把冻结的 VLA 当作可重试的接触原语。
- [The Harness](https://arxiv.org/abs/2612.39739) 按「代码 → 学到的策略 → LLM」逐级上报:RoboDojo 39.59 分,所调 VLA 单跑 33.95。
- [S²Ctrl](https://arxiv.org/abs/2612.45130):VLM 异步前瞻,由 1.71M 参数的模块决定是否引导 VLA;π0.5 平均 +3.31 点。
- [Reflex-RUA](https://arxiv.org/abs/2612.47935) 把常规操作交给自训的世界动作模型,恢复和精细步骤才切到慢的 GPT-6.3 Astra 分支;9B 顾问改写子任务措辞,4B 判官每 400 ms 检查一次进度,需要时才唤醒 Astra。每个 RoboDojo 回合:Turbo 模式 3.42 美元、15.88 分钟,Flash 模式 1.52 美元、11.91 分钟;HexaShell 5.02 美元、17.42 分钟,RoboProbe 26.10 美元、39.00 分钟。等 Astra 仍占运行时间的 83% / 70%。仅仿真。
- VLA 一侧,[DM1-Flash](https://arxiv.org/abs/2612.44337)(5B VLA,178 个真机任务共 534 次)成功率 62.92%,GPT-6.3 Astra 74.16%;但每小时成功 24.86 对 2.26。[VTA](https://arxiv.org/abs/2612.19032)(先做视频规划,按规范归 WAM)在 5 个未见真机任务上 81%,Astra 直接控制 84%;完成时间约 25 秒对约 15 分钟。

<a name="d6"></a>

## 6. 实时与动态任务

- **不暂停就接近 0。** [RUABench](https://arxiv.org/abs/2612.25287) 把仿真时间绑到推理墙钟。从离线到 1× 实时,GPT-6.2 Astra 9.77%→1.46%,Opus 5.5 10.96%→2.74%;推理占在线时间的 53.5–87.1%。[Thinking Faster](https://arxiv.org/abs/2612.06920) 让仿真人形骑车:冻结时钟时,Opus 5.5 首骑 9 次完成 5 次;每步限 3 秒或实时运行,0/9。
- **实时下多想没用。** RUABench 里 Astra 的推理强度从 low 调到 xhigh,离线得分 23.45→38.82,实时只多 0.34。
- **把思考时间算进去。** [ThinkTime-Bench](https://arxiv.org/abs/2612.48092) 按给定 GPU 的耗时给每次调用计时。每个动作前都先推理,只保住 39–64% 的分数;算力快 1.8–8 倍才追上;用慢 agent 的决策离线训出的快决策器,能保住它九成的质量(摘要)。
- **速度本身是能力。** [RoboShadow](https://arxiv.org/abs/2612.09980) 把推理时间计入仿真时钟。同一个 GPT-6 Astra 改用 ultrafast 档,SR 20.1%→31.5%。
- **动态任务仍未解决。** OmniRUA 报告,RUABench 动态子集 17 个任务上,所有系统 SR 为 0%,含 GPT-6.3。[RoboLive](https://arxiv.org/abs/2612.15093) 是少数不暂停仿真、抓运动物体的工作;[KalmanAgent](https://arxiv.org/abs/2612.50234) 给冻结 agent 加上卡尔曼式的预测与更新来抓运动目标(摘要,无数字)。
- **VLA 一侧在拉开距离。** π0.5 60 Hz 版抛接 23,414 次,成功率 99.7%;RUA 还没碰这类任务。

<a name="d7"></a>

## 7. 结论状态

| 说法 | 状态 | 关键证据 |
| --- | --- | --- |
| 在当前延迟下,在环 RUA 做不了动态任务 | 已确立 | RUABench 实时档最高 2.74%;TSAF 直接控制 0/20;另有 3 组独立结果接近 0 |
| agent 离线、快控制器在线,能做动态和接触任务 | 部分成立 | TSAF 真机 75% / 65% / 45%;[VSAP](https://arxiv.org/abs/2612.36946) LIBERO-Dynamic 81.2%;两者任务数都少 |
| 能被实时打断并改目标 | 部分成立 | LiveRUA 真机中断 90/90,但不测任务是否完成 |
| agent 移出测试时环路是趋势 | 部分成立 | 零调用程序在已知任务上到榜首水平;但 RoboDojo 自报最高的是在线系统 [Uni-MemRSI](https://arxiv.org/abs/2612.41662)(93.15%);正在收敛到「程序优先、覆盖不到才调模型」 |

<a name="d8"></a>

## 8. 开放问题与值得做的实验

> **1. agent 在线还是离线?**
>
> 不暂停仿真,在同一批任务上比较全在线、离线程序、程序优先加失败时唤起三种部署的成功率、延迟和成本。

> **2. 何时决策、何时再看。**
>
> [One More Look](https://arxiv.org/abs/2612.18240) 中,前沿模型第一步就丢掉 63 个可达目标里的 16–22 个。让 agent 和高频执行层异步运行,在同一时间预算下比较逐步调用、流式输出、离线程序加失败唤起三种做法。

> **3. 对等加速的比较。**
>
> PodeRUA 每回合比 π0.5 快,只有这一篇论文的证据,对比的 π0.5 也没加速。两边做同等优化(量化、投机解码、同一张 GPU)的比较还没有。

> **4. 统一口径。**
>
> 同时报单次推理时间、触发到指令的延迟和整回合墙钟,系统之间才能比较。

---

与 RUA 综述同步维护([镜像](../rua_survey/RUA_Survey.md),同步于 2027-01-01,综述 rev 214)。标「摘要」的条目,数字只来自摘要。欢迎用 PR 更正和补充。
