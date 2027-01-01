# Wow-RUA

**Robot-Use Agent(RUA):怎么训、怎么提速、往哪里走。**

RUA 是自己操作机器人的通用基础模型:测试时动作由模型本身给出,形式是文本位姿、工具调用或代码,在多轮闭环里每轮读新观测和执行回执。它和 VLA(用机器人数据训练、靠动作头或动作 token 出动作的 VLM)、WAM(把未来画面和动作一起预测的视频生成模型)并列,是第三种范式。

这个仓库沿四个轴跟踪 RUA:**训练方法、RL 设计、效率、架构**。仓库 fork 自 [awesome-rua-vla-wam](https://github.com/DravenALG/awesome-rua-vla-wam),原来的列表原样保存在 [awesome-rua-vla-wam.md](awesome-rua-vla-wam.md)。

| 页面 | 内容 |
| --- | --- |
| 🏋️ [Train RUA](train_rua/README.md) | 训练方法、数据来源、RL 配方、底座、模型侧架构 |
| ⚡ [Deploy RUA](deploy_rua/README.md) | 延迟、单次调用提速、减少调用、运行时架构、实时任务 |
| 📖 [RUA 综述](rua_survey/RUA_Survey.md) | 完整综述:核心工作卡片、归档、结论状态、评测 |
| 📚 [awesome-rua-vla-wam.md](awesome-rua-vla-wam.md) | 上游列表(RUA、VLA、WAM、策略、数据集、基准),跟上游同步 |

数字除特别说明外都是各论文自报。截至 2027-01-01。

## 📌 现状

- **真机单步任务已经可用,多步和动态任务还不行。** [PhAIL](https://arxiv.org/abs/2612.16633) 在从 DROID 原句抽取的真机任务上测得 GPT-6.2 Astra 81.1%,高于它测过的所有 VLA 和 WAM;多步任务上所有系统都不超过 37%。
- **harness 和模型一样重要。** 同一个 GPT-6 Astra 换用更好的 harness,RoboDojo 从 22.48% 到 71.74%([HERON-WorldRUA](https://arxiv.org/abs/2612.29099));同一个 harness 里从 GPT-6 换到 GPT-6.3 Astra,从 29.6% 到 88.9%([Robo-Pi](https://arxiv.org/abs/2612.38661))。模型越强,接口的收益越小。
- **开源后训练在真机短任务上追上来了。** [RUA-R1](https://arxiv.org/abs/2612.41437) 在同一 harness 下真机打平 Astra(41/50 对 40/50),但同 harness 的仿真均值仍差约 17 点,多数高分来自训练过的基准。
- **在环 RUA 还做不了动态任务。** 模型思考时仿真不暂停,GPT-6.2 Astra 在 [RUABench](https://arxiv.org/abs/2612.25287) 上从 9.77% 降到 1.46%。

## 🗺️ 发展脉络

起点是 2026-09-03 GPT-6 Astra 发布。此后的主题依次是 harness → 对照与后训练 → 提速 → 降低训练成本,产品化和竞赛同时进行。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/timeline-dark.svg">
  <img alt="发展脉络:2022 到 2026 年 RUA 的各个阶段,2026-09-03 GPT-6 Astra 发布是起点" src="assets/timeline-light.svg" width="100%">
</picture>

## 🧭 四个轴的方向

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/axes-dark.svg">
  <img alt="四个轴的关系:训练给 RL 热启动,RL 定下的思考额度决定效率;架构决定 RL 能否起步、示教能否用仿真真值生成" src="assets/axes-light.svg" width="100%">
</picture>

### 🏋️ 1. 训练方法

**现状**

- 监督有五个来源:蒸馏前沿或开源 agent、仿真特权脚本、agent 合成的环境、真机数据,以及刻意构造的失败恢复数据。
- 老师模型正在被拿掉。[Datum](https://arxiv.org/abs/2612.35146) 和 [PodeRUA](https://arxiv.org/abs/2612.45377) 用仿真真值生成示教;PodeRUA 的 2B 模型不调前沿模型,LIBERO 就到 90.2%。
- 具身持续预训练目前只多约 1.5–3 点([η0](https://arxiv.org/abs/2612.40976)、[MidRobo](https://arxiv.org/abs/2612.43021))。

**方向**

- 让监督量随仿真扩展,而不是随老师调用或人类示教扩展。
- 把恢复数据当成必需品:去掉它,PodeRUA 的 RoboDojo 从 30.1% 降到 23.8%。
- 动作原生主干是还没下定论的押注。π1 的消融里,专门训练的主干每小时长程成功 9.8 次,现成 Qwen3-VL 主干 3.4 次;RUA 一侧最接近的是 Ora(13.5k 小时真机数据 mid-training),但还没人做过这个对比。

> **开放问题:** 文本动作本身有没有好处?同底座、同数据,比较文本动作和连续动作头。→ [Train RUA §2、§4](train_rua/README.md#s2)

### 🎯 2. RL 设计

**现状**

- 配方已经收敛:一回合是多轮对话,组内算相对优势,整回合的 token 共享同一优势,全成或全败的组丢弃。
- 算力从约 5 万 H100 等效小时([PEAR](https://arxiv.org/abs/2611.18562))降到 3k–11k GPU 小时。
- 纯 RL 不掉通用能力(4 例没有可测下降);SFT 路线会掉一些(Datum 的 ERQA 50.0→46.5)。

**方向**

- 用接口和课程解决冷启动,不靠示教。照 PEAR 的做法直接对 4B 模型做 RL,1,952 次尝试只成功 4 次;代码接口、课程和脚本示教 SFT 能解决。
- 特权信息只进奖励(Robota-PD 的老师、CaPtain 的物理 critic、Neso 的进度),测试时都不需要。
- 少浪费 rollout:[GoodRUA](https://arxiv.org/abs/2612.44628) 把有信息的组从 17.9% 提到 51.0%。
- 把思考额度写进奖励:[PEAR-Go](https://arxiv.org/abs/2612.29072) 每回合生成的 token 少 78%。
- 在线蒸馏成了 RL 的对手:[Robo-MOPD](https://arxiv.org/abs/2611.30997) 在 LIBERO-10 上比在线 RL 高 13.0 点。

> **开放问题:** 留出任务上的泛化。目前只有 PRIME 和 RoMA 做了全留出评测。→ [Train RUA §3](train_rua/README.md#s3)

### ⚡ 3. 效率

**现状**

- 前沿模型每次调用 5–45 秒;训练过的开源 RUA 每步 58 ms 到 1 秒(Ora 最快);60 Hz 版 π0.5 每次调用 9.64 ms。
- 按一回合的模型总时间算,2B 的 PodeRUA 已经少于未加速的 π0.5(0.6 对 4.1 秒)。

**方向**

- 推理越来越短,甚至不推理:PEAR 每次决策约 3.23k 思考 token,FlashRobo 中位数 454,Lento 不写显式思维链。
- 把 LLM 推理服务的手段搬到机器人上。PodeRUA 裁掉输出层用不到的行、用 8 位权重、按代码模板做投机解码,每轮从 1.17 秒降到 0.22 秒。[Guava](https://arxiv.org/abs/2606.18363) 蒸馏出的 4B 每次调用 0.587 秒,走 API 的老师要 4.168 秒。
- 一回合少调几次:
  - 动作分块:[GPT-Policy](https://arxiv.org/abs/2609.19138) 每回合决策从 81.4 次降到 43.5 次;
  - 少审查:[FastHarness](https://arxiv.org/abs/2610.31427) 每回合 token 从 1.83M 降到 0.93M;
  - 把接触交给策略:[EBench](https://arxiv.org/abs/2610.35832) 每次成功的成本从 16.82 美元降到 4.99 美元。

> **开放问题:** 对等的比较。PodeRUA 对 π0.5 只有这一篇论文,对比的 π0.5 还没加速。→ [Deploy RUA §2–4](deploy_rua/README.md#d2)

### 🏗️ 4. 架构

**🧠 模型侧**

- 动作形式决定训练能不能起步。同一底座,PRIME 用位姿只有 1.6%,用代码 19.0%。
- 把几何交给 harness。PodeRUA 的模型只出 2D 点和 3D 偏移;去掉偏移,RoboDojo 从 30.1% 降到 11.6%。
- 和 VLA、WAM 的边界按一条规范分([综述 2.1](rua_survey/RUA_Survey.md#b34004)):执行的动作从模型自己的输出层出来(文本、代码、工具调用,或词表里的动作 token),就是 RUA;否则看训练时预测不预测未来画面,预测的是 WAM,不预测的是 VLA。按这条规范,[Ora](https://arxiv.org/abs/2612.49210)(学到的动作码本,每步 58.1 ms)和 [Unified-RUA](https://arxiv.org/abs/2612.16356)(保留 token)是 RUA,π1 是 WAM,[JevBot](https://arxiv.org/abs/2612.38446)(分类头,不生成 token)是 VLA。

**⚙️ 运行时**

- 让思考和动作重叠。[AsyncRUA](https://arxiv.org/abs/2612.35234) 把每次衔接的空等从 170.5 ms 压到 8.0 ms;[ACAP](https://arxiv.org/abs/2611.31205) 把一台机器人拆成多个异步编码 agent,真机用时少 28.2%。
- 把快环路放在模型下面。[ForceHarness](https://arxiv.org/abs/2611.21099) 在冻结的 Astra 下面跑 1 kHz 力控,6 个真机力控任务从 2/60 到 54/60;[LiveRUA](https://arxiv.org/abs/2612.34811) 触发后 156.8 ms 刹停。
- 把 agent 移出快环路。[TSAF](https://arxiv.org/abs/2612.32909) 把 agent 蒸馏成视觉运动策略,3 个真机动态任务 75% / 65% / 45%;同一个 agent 直接控制是 0%。

**方向:** 先跑程序,失败了才调模型,快控制器始终在线。

> **开放问题:** 同一批任务、仿真不暂停,比较全在线 agent、离线程序、失败时唤起 agent 的程序三种做法。→ [Train RUA §5](train_rua/README.md#s5)、[Deploy RUA §5–6](deploy_rua/README.md#d5)

## 🔄 同步

📖 **综述。** 线上综述是源头。`rua_survey/RUA_Survey.md` 用 `rua_survey/sync/` 里的脚本重新导出,步骤见[同步说明](rua_survey/sync/README.md)。Train RUA 跟随综述 4.1,Deploy RUA 跟随 4.3。

📚 **上游。** `awesome-rua-vla-wam.md` 是上游 README 的逐字拷贝。同步时用上游最新的 README 覆盖它,不要把上游 merge 进这个 README。

```bash
git fetch https://github.com/DravenALG/awesome-rua-vla-wam main
```

```bash
git show FETCH_HEAD:README.md > awesome-rua-vla-wam.md
```

然后把上游新增的 RUA 条目和综述对一遍,漏收的补进综述。

📐 **图。** 四张图由 `assets/make_figures.py` 生成,每张都有深色和浅色两份(`*-dark.svg`、`*-light.svg`),页面用 `<picture>` 按 GitHub 的主题自动切换。改数据后重跑 `python3 assets/make_figures.py`。

## 🙏 致谢

基于 [awesome-rua-vla-wam](https://github.com/DravenALG/awesome-rua-vla-wam) 及其贡献者。这里的方向判断和数字都来自我们的综述。
