# ⚡ Deploy RUA: Efficiency Design and Runtime Architecture

How Robot-Use Agents (RUAs) are made fast enough to run on robots: how long one model call takes, how many calls an episode needs, and how the runtime is arranged so the robot does not wait for the model. Training methods and model-side architecture are in [Train RUA](../train_rua/README.md).

Speed depends on two things: how fast one call is, and how many calls an episode makes. Small open models are now at 0.1–1 s per call, and the 2B PodeRUA already spends less model time per episode than an unaccelerated π0.5 (0.6 vs 4.1 s). Engineering has cut the robot's idle gaps and the response to interruptions to around a hundred milliseconds. Frontier models still take 5–45 s per call, some over 2 minutes. When the simulator is not paused, in-loop RUAs score close to zero on dynamic tasks; every approach that handles dynamic tasks moves the agent out of the fast loop.

All numbers are self-reported by each paper unless stated otherwise; hardware and measurement differ, so compare orders of magnitude. Dates are the first arXiv version in 2026.

**Contents**

1. ⏱️ [Four ways to measure latency](#1-four-ways-to-measure-latency)
2. 📊 [Latency at a glance](#2-latency-at-a-glance)
3. 🏎️ [Faster single calls](#3-faster-single-calls)
4. 🔁 [Fewer calls per episode](#4-fewer-calls-per-episode)
5. ⚙️ [Runtime architecture](#5-runtime-architecture)
6. 🏃 [Real-time and dynamic tasks](#6-real-time-and-dynamic-tasks)
7. ✅ [Status of claims](#7-status-of-claims)
8. ❓ [Open questions and experiments worth running](#8-open-questions-and-experiments-worth-running)

How the runtime is split: a slow agent loop makes decisions, fast loops below it execute and watch, and some systems move the agent out of the loop entirely.

```mermaid
flowchart TB
    subgraph SLOW["🐢 Agent loop · 0.1–45 s per call"]
        A["🤖 RUA<br/>frontier or trained model"] -- "pose, tool call or code" --> H["🧰 Harness"]
        H -- "receipt and new image" --> A
    end
    subgraph FAST["⚡ Fast loops · 20 Hz to 1 kHz"]
        C["Controller, VLA or learned policy"]
        M["👀 Monitor or judge · 2–35 Hz"]
    end
    H --> C
    M -- "brake" --> C
    M -. "wake the agent" .-> A
    subgraph OFF["📦 Agent out of the loop"]
        P["Offline program or distilled policy<br/>TSAF, Cléo, COAP, SEEK"]
    end
    A -. "writes or trains offline" .-> P
    P --> C
```

## 1. Four ways to measure latency

Papers report four different quantities, and they cannot be compared with each other:

| Metric | What it counts | Example |
| --- | --- | --- |
| Inference time per call | One forward generation, model only | [SPAR](https://arxiv.org/abs/2612.22941): 92 ms per step in simulation |
| Trigger to command | From an event (a new frame, an interruption) to the command leaving the agent | [LiveRUA](https://arxiv.org/abs/2612.34811): 156.8 ms from trigger to brake |
| Monitoring frequency | How often a watcher looks at the scene | [OmniRUA](https://arxiv.org/abs/2612.45239): monitor at 27–35 Hz |
| Episode wall clock | Whole episode, including robot motion and waiting | [RUA-R1](https://arxiv.org/abs/2612.41437): timed real tasks 64.9 s on average, Astra 232.0 s |

SPAR shows why the first is not enough: 92 ms per step, but after each waypoint it waits for the controller to arrive; on the real robot a step takes 268–349 ms.

## 2. Latency at a glance

Per-step latency, fastest last. Frontier models, Cosmos3-Nano and π0.5 were measured by [Astranomy](https://research.nvidia.com/labs/srl/projects/astranomy/); the rest are self-reported.

| System | Kind | Per step | Measurement |
| --- | --- | --- | --- |
| GPT-6 Astra, direct control | Frozen frontier model | 18.56 s | Per inference call, Astranomy on RoboLab-120 |
| GPT-6 Astra + Codex | Frozen frontier model | 13.37 s | Per inference call, Astranomy |
| [PyRUA-Coder](https://arxiv.org/abs/2612.17172) 27B | Trained open RUA | ~1 s | Per turn, self-reported |
| [Lento 1.0](https://arxiv.org/abs/2612.18627) 27B | Trained open RUA | 0.89 s | Real robot end to end, excluding network |
| [CaPtain](https://arxiv.org/abs/2610.40799) 4B | Trained open RUA | 0.76 s | Per turn, two consumer GPUs, 4-bit quantization |
| Cosmos3-Nano | Robot foundation model (WAM) | 0.714 s | Per call, Astranomy |
| [Guava](https://arxiv.org/abs/2606.18363) 4B | Trained open RUA | 0.587 s | Per call, one RTX 5090; the GPT-5.4 teacher over API takes 4.168 s |
| [PodeRUA](https://arxiv.org/abs/2612.45377) 2B | Trained open RUA | 0.22 s | Per turn, one A6000; pruned vocabulary, 8-bit weights, template speculative decoding (1.17 s without) |
| [Unified-RUA](https://arxiv.org/abs/2612.16356) 4B | Trained open RUA | 0.204 s | Mean per segment; median 95 ms on turns that output actions directly |
| [SPAR](https://arxiv.org/abs/2612.22941) 9B | Trained open RUA | 92 ms | Simulation, two cameras, one RTX 5090D |
| [Ora](https://arxiv.org/abs/2612.49210) 9B | Robot foundation model (VLA) | 58.1 ms | Median per action step, B200 FP4 |
| [π0.5](https://arxiv.org/abs/2504.16054) | Robot foundation model (VLA) | 47 ms | Per call, Astranomy |
| [π0.5 60 Hz](https://arxiv.org/abs/2612.42549) | Robot foundation model (VLA) | 9.64 ms | Per call P50, RTX 5090 |

Trained open RUAs are at 0.09–1 s per step, one to two orders of magnitude behind the accelerated π0.5. Ora, the closest VLA to an RUA (text reasoning and learned action tokens in one stream), sits in between at 58 ms.

## 3. Faster single calls

- **Shorter reasoning.** PEAR uses about 3.23k thinking tokens per decision → [FlashRobo](https://arxiv.org/abs/2612.36461) median 454 → [Fast-RUA](https://arxiv.org/abs/2612.06021) 100–300 tokens per response → Lento writes no explicit chain of thought → [JevBot](https://arxiv.org/abs/2612.38446) generates no tokens. How these are trained is in [Train RUA §5](../train_rua/README.md#5-model-side-architecture).
- **Thinking on demand.** Unified-RUA skips thinking on 88% of turns; [η0-RL](https://arxiv.org/abs/2612.45317) trains low / medium / xhigh reasoning-effort groups; [PEAR-Go](https://arxiv.org/abs/2612.29072) sets a thinking budget per turn.
- **Decoding acceleration.** PodeRUA cuts each turn on one A6000 from 1.17 s to 0.22 s while LIBERO-PRO success stays at 58.3–58.6%, in three steps:
  1. Keep only the 32,842 output rows used in training (of 248,320): 0.96 s.
  2. 8-bit weights: 0.66 s.
  3. Draft on CPU from code-template rules and an n-gram table of the training data, then verify by speculative decoding: 0.22 s. Each forward pass confirms 8.6 tokens on average; the model itself writes only 12% of the tokens, mostly coordinate digits.
- **Quantization.** CaPtain runs 4-bit on two consumer GPUs at 0.76 s per turn. Ora on an RTX PRO 6000 goes from 145.7 ms (BF16) to 107.9 ms (NVFP4); BF16 vs FP8 costs 72.6% vs 69.0% in its simulation suite.
- **Speculative decoding with a draft model.** Ora uses a six-layer, ~1.5B DFlash2 drafter; text throughput on H200 FP8 rises from 192 to 775 tok/s. Served with SGLang (TensorRT on the robots): 58.1 ms per step on B200 FP4, 80.5 ms on H200 FP8.
- **Distill to a local model.** Guava's 4B student takes 0.587 s per call on one RTX 5090 against 4.168 s for its GPT-5.4 teacher over API. Calls per episode stay similar (9.60 vs 10.10), so request time per episode falls from 42.10 to 5.64 s, with 66.7% fewer generated tokens.
- **Prune what the robot does not use.** [WoI-RUA](https://arxiv.org/abs/2612.51082) records which MoE experts fire while a frozen model writes robot code, and deletes the rare ones without retraining. DeepSeek V4.1 Flash without two thirds of its experts goes 57.6%→56.0% on 500 RoboTwin episodes and from 140 to 51 GB of GPU memory (weights only). On an RTX PRO 6000 it runs at 86.9 tokens/s and 181 s per episode, against 24.2 tokens/s and 662 s with layer offloading; on an RTX 5090 with an expert cache, 59.9 tokens/s and 274 s. Expert selection and testing use the same 50 tasks with different seeds.
- **Dedicated hardware.** [RUAcc-3D](https://arxiv.org/abs/2612.11103) uses a dedicated chip: about 160 minutes per success → under 3 minutes (the chip is an architectural simulation).

## 4. Fewer calls per episode

Model time per episode = time per call × calls per episode.

- **Per-episode model time.** A successful PodeRUA episode makes about 3 calls, 0.6 s of model time in total. On the same A6000, π0.5 takes 0.155 s per call and 26.7 calls, 4.1 s in total; [Fast-WAM](https://arxiv.org/abs/2603.16666) 2.1 s. This counts model time only, not arm motion. The π0.5 in this comparison is not accelerated: at the 60 Hz version's 9.64 ms per call, 26.7 calls would be about 0.26 s (different GPU, order of magnitude only).
- **Several actions per turn.** RUA-R1 allows up to 4 actions per turn, 5.5 points above one action per turn on LIBERO-PRO. FlashRobo states that "one decision outputs one pose", so its inference rate and control rate are still tied. [EVA](https://arxiv.org/abs/2612.09399) outputs several waypoints per turn: 69→82%.
- **Let the program correct itself between calls.** In [Robo-Pi](https://arxiv.org/abs/2612.38661), programs that correct themselves between calls give Astra 40.1% more action sequences with 7.4% fewer calls. [PyRUA-Lean](https://arxiv.org/abs/2610.01939) checks and retries inside a unit: +8.6 points with 65% fewer input tokens. [RUIBench](https://arxiv.org/abs/2611.31115): the program form leads by 23 points in simulation but falls behind on the real robot.
- **Chunk the actions.** [GPT-Policy](https://arxiv.org/abs/2609.19138): with action chunks, 70% success, 43.5 decisions and 9.40 min per episode; without, 30%, 81.4 decisions, 16.69 min. [Embo-Harness](https://arxiv.org/abs/2611.31201): adding a short action-sequence tool lifts success 83.3→90.0% and cuts harness time 14.6→10.5 min.
- **Review less often.** [FastHarness](https://arxiv.org/abs/2610.31427) uses stage memory across episodes to decide when Astra reviews a frozen π0.5: tokens per episode 1.83M→0.93M, episode time 85.5→52.0 min (simulation, 4 RoboDojo tasks). [SenseNova-RoboRSI](https://arxiv.org/abs/2610.22471) reviews every 4 steps instead of every step: −63.5% tokens, success 23.61→25.83%. [TaskJev](https://arxiv.org/abs/2612.50648) replaces periodic VLM polling with a trained streaming verifier whose scoring latency stays nearly flat as history grows (abstract).
- **Hand the action to a policy.** In [EBench](https://arxiv.org/abs/2610.35832), Astra delegating to π0.5 drops calls per episode from 42.6 to 23.7 and cost per success from USD 16.82 to 4.99, while success rises 46.7%→53.0%. [Spotter](https://arxiv.org/abs/2609.36808) inverts the roles: the VLA leads and the VLM is called only on errors, screened by a local Qwen judge (−37% judge calls, −66% tokens, −2.0 points); successful episodes take 72 s vs 155 s for a VLM-led design at the same 56% success.
- **Split thinking from acting.** [Neso-Flash](https://arxiv.org/abs/2612.49170): a Thinker spawns a non-thinking Actor inside one model; on LIBERO it executes 0.641 vs 0.154 actions per second, uses 164.86 vs 789.64 tokens per action, and finishes successful episodes in 147.8 vs 321.9 s excluding simulation. [Second Nature](https://arxiv.org/abs/2612.47702): a LoRA habit mode acts without reasoning and falls back to thinking on failure signs; per turn 13.6→1.1 s, median episode 162.9→10.8 s, real-robot latency per turn 25.1→5.3 s.
- **Route thinking and calls.** [Unified-RUA](https://arxiv.org/abs/2612.16356): removing the thinking router costs only 0.6 points. [E5prit](https://arxiv.org/abs/2612.43366): after offline evolution, only 1.8% of episodes call the LLM. [Kairos 3.2](https://arxiv.org/abs/2612.00978): an agent-steerable WAM needs 1.09 agent calls per episode. [LazyRUA](https://arxiv.org/abs/2612.42814) distills the planner into a 146k-parameter continuation controller: planner calls −26.3%.
- **The cost of calling less.** [ReCaP](https://arxiv.org/abs/2612.17848): 62% when calling on demand, 83% when the same model is called every step.
- **Context budget.** [SKIM](https://arxiv.org/abs/2612.39037) selects records by channel: LIBERO-10 tokens −53.0%. [InfiniRUA](https://arxiv.org/abs/2612.32891) compresses history asynchronously in the background over a 10-hour session: 7.40 tasks per hour, flat history 8.30; hierarchical history 56/80 vs flat 49/80 (p = 0.21).

## 5. Runtime architecture

### Overlap thinking and acting

- [AsyncRUA](https://arxiv.org/abs/2612.35234) predicts the next instruction speculatively while the current one executes: idle gap per handoff 170.5 → 8.0 ms, episodes 1.28–1.45× faster, success unchanged (frozen SPAR-9B, simulation).
- [SpecRUA](https://arxiv.org/abs/2612.14929) executes speculatively: latency up to −19%.
- [ACAP](https://arxiv.org/abs/2611.31205) splits one robot into several persistent coding agents that reason asynchronously per control group, with a lead agent that schedules or takes over. On real robots (25 settings), task-balanced time falls 19.04→13.67 min (−28.2% vs a single agent). Total reasoning time actually grows by 4.95–6.29 min; the saving comes from overlapping reasoning with execution (8.17–9.51 min), while moving several arms at once saves only 0.14–0.18 min.
- [Robodive](https://robodives.github.io/) streams end-effector phases over SSE and runs three clocks in full duplex (planning 0.4–1.3 Hz, tracking 5–30 Hz, trajectory 50–100 Hz). In its 10-episode libero_spatial ablation, per-step calls get 4/10 at 55.03 s per episode, while half duplex gets 10/10 at 5.97 s with one model call (repository report; the README gives a different table).
- [StreamRUA](https://arxiv.org/abs/2612.26902) streams a DSL line by line and checks it against live 3D trajectories before execution: LIBERO-PRO 80 tasks 63.8%, 25.7 s per episode.
- [StreamingRUA](https://arxiv.org/abs/2612.37232) (theory): moving while waiting for the LLM uses up reachability for later requests; turning 10 ms later on a catching task gives +12.34 points (simulation).
- [DuoRUA](https://arxiv.org/abs/2612.46803) says the next step aloud and speaks, listens and moves at once; when the first choice is wrong, on-time success 44.0%→67.8% (simulation, synthetic speech).

### Monitor, interrupt, brake

- [LiveRUA](https://arxiv.org/abs/2612.34811) wraps a frozen planner with a 2 Hz monitor and a 20–30 Hz soft brake. Real robot, 3 tasks × 30 runs: every interruption succeeded, 0 false stops, trigger 156.8 ms. It tests braking only, not task completion.
- [OmniRUA](https://arxiv.org/abs/2612.45239) puts monitoring, voice interruption and planning in one model: monitor at 27–35 Hz, stop-arm command in 57–85 ms (excluding image capture and braking). Piper, 6 tasks, 167/180, no baseline.
- [Glancer](https://arxiv.org/abs/2612.24607) fine-tunes a 4B online judge at 29 ms per check: dynamic tasks 41/50, Astra with periodic checks 0/50.
- [Fast Monitor, Slow Agent](https://arxiv.org/abs/2612.26338) trains a staged monitor with GRPO to decide when to interrupt a code policy: offline recall 19.82→96.40%.
- [RoC](https://arxiv.org/abs/2611.26341) wakes the agent only when a task-state monitor asks: RMBench +24.0 points.
- [ForceHarness](https://arxiv.org/abs/2611.21099) closes the force loop below the model (Polymetis at 1 kHz, a guard at 50 Hz, the harness at a median 14.9 Hz) and ends primitives on contact events rather than a clock, which is what makes a decision every few seconds workable. On a Franka FR3 without a wrist force sensor, Astra goes from 2/60 to 54/60 across six tasks.

### Move the agent out of the fast loop

- [TSAF](https://arxiv.org/abs/2612.32909) lets a frontier agent demonstrate in a frozen simulator, then distills a visuomotor policy. Real robot, 3 dynamic tasks × 20 runs: 75% / 65% / 45%; the same agent in direct real-time control: 0%.
- [Cléo](https://arxiv.org/abs/2612.07934): the agent builds a simulator, makes data and trains π0.5; the student needs about 0.3 s of inference per successful grasp (Astra direct control: 74 s).
- [Code-Guided Policy Learning](https://arxiv.org/abs/2612.46251): a program teacher distills a 3.1–4.5M-parameter student running at 20 Hz; real mug hanging 15/15.
- [Coding Agents as Task Compilers](https://arxiv.org/abs/2612.40577) compile tasks into frozen experts: 0.38 s per action in Minecraft (Astra playing directly: 3.7–4.4 s).
- Program first, model only when coverage runs out: [SEEK](https://arxiv.org/abs/2611.33915) and [Instant-RUA](https://arxiv.org/abs/2612.46283) (successful runs compiled into programs and reused by aligning contact points; 6 suites 82.6→95.9%). [COAP](https://arxiv.org/abs/2610.12369) writes all decisions as code with a shared library and calls no model at test time: RoboDojo 42 tasks 70.24%.

### Agent over a VLA

- [Harness VLA](https://arxiv.org/abs/2607.08448) uses a frozen VLA as a retryable contact primitive.
- [The Harness](https://arxiv.org/abs/2612.39739) escalates step by step: code → learned policy → LLM; RoboDojo 39.59, the VLA alone 33.95.
- [S²Ctrl](https://arxiv.org/abs/2612.45130): a VLM looks ahead asynchronously and a 1.71M-parameter module decides whether to steer the VLA; π0.5 +3.31 points on average.
- [Reflex-RUA](https://arxiv.org/abs/2612.47935) routes routine manipulation to a trained world-action model and switches to a slow GPT-6.3 Astra branch for recovery and precision steps; a 9B advisor rephrases subtasks and a 4B judge checks progress every 400 ms and wakes Astra only when needed. Per RoboDojo episode: USD 3.42 and 15.88 min (Turbo) or USD 1.52 and 11.91 min (Flash), against USD 5.02 and 17.42 min for HexaShell and USD 26.10 and 39.00 min for RoboProbe; waiting for Astra is still 83% / 70% of runtime. Simulation only.
- On the VLA side, [DM1-Flash](https://arxiv.org/abs/2612.44337) (5B VLA, 178 real tasks, 534 runs) succeeds 62.92% vs GPT-6.3 Astra 74.16%, but with 24.86 vs 2.26 successes per hour. [VTA](https://arxiv.org/abs/2612.19032) reaches 81% on 5 unseen real tasks vs Astra direct control 84%, in about 25 s vs about 15 minutes.

## 6. Real-time and dynamic tasks

- **Close to zero without pausing.** [RUABench](https://arxiv.org/abs/2612.25287) ties simulator time to inference wall clock. From offline to 1× real time, GPT-6.2 Astra drops 9.77%→1.46% and Opus 5.5 10.96%→2.74%; inference takes 53.5–87.1% of online time. In [Thinking Faster](https://arxiv.org/abs/2612.06920), a simulated humanoid rides a bike: with the clock frozen, Opus 5.5 finishes 5 of 9 first rides; with 3 s per step or real time, 0/9.
- **More thinking does not help in real time.** In RUABench, raising Astra's reasoning effort from low to xhigh lifts the offline score 23.45→38.82 but the real-time score by only 0.34.
- **Charge the thinking time.** [ThinkTime-Bench](https://arxiv.org/abs/2612.48092) charges each call the time it would take on a given GPU. Reasoning before every action keeps only 39–64% of its score; it catches up only with 1.8–8× faster compute, and fast deciders trained offline on the slow agent's decisions keep nine tenths of its quality (abstract).
- **Speed is a capability.** [RoboShadow](https://arxiv.org/abs/2612.09980) counts inference time on the simulator clock. The same GPT-6 Astra on its ultrafast tier goes from 20.1% to 31.5%.
- **Dynamic tasks are still unsolved.** OmniRUA reports that on RUABench's 17-task dynamic subset, every system scores 0%, including GPT-6.3. [RoboLive](https://arxiv.org/abs/2612.15093) is one of few works that catch moving objects without pausing the simulator; [KalmanAgent](https://arxiv.org/abs/2612.50234) adds Kalman-style predict and update to a frozen agent for moving targets (abstract, no numbers).
- **The VLA side keeps pulling ahead.** π0.5 60 Hz catches and throws 23,414 times at 99.7% success; RUAs have not attempted this kind of task.

## 7. Status of claims

| Claim | Status | Key evidence |
| --- | --- | --- |
| At current latency, in-loop RUAs cannot do dynamic tasks | Established | RUABench real-time tier at most 2.74%; TSAF direct control 0/20; three more independent results near zero |
| With the agent offline and a fast controller online, dynamic and contact tasks work | Partly holds | TSAF real robot 75% / 65% / 45%; [VSAP](https://arxiv.org/abs/2612.36946) LIBERO-Dynamic 81.2%; few tasks in both |
| RUAs can be interrupted in real time and change goals | Partly holds | LiveRUA real-robot interruptions 90/90, but task completion is not measured |
| Moving the agent out of the test-time loop is the trend | Partly holds | Zero-call programs reach leaderboard-top levels on known tasks, but RoboDojo's highest self-report is the online [Uni-MemRSI](https://arxiv.org/abs/2612.41662) (93.15%); designs are converging on "program first, call the model when coverage runs out" |

## 8. Open questions and experiments worth running

1. **Online or offline agent?** Without pausing the simulator, compare fully online, offline programs, and program first with failure-triggered calls on the same tasks, reporting success, latency and cost.
2. **When to decide and when to look again.** In [One More Look](https://arxiv.org/abs/2612.18240), frontier models drop 16–22 of 63 reachable goals on the first step. Run the agent asynchronously with a high-rate execution layer, and compare per-step calls, streamed output, and offline programs with failure wake-ups at the same time budget.
3. **Matched acceleration.** PodeRUA's per-episode advantage over π0.5 comes from a single paper and an unaccelerated π0.5. A comparison with equal optimization on both sides (quantization, speculative decoding, same GPU) is still missing.
4. **One metric.** Report per-call inference time, trigger-to-command latency, and episode wall clock together, so systems can be compared.

---

Maintained alongside our Chinese RUA survey ([mirror](../rua_survey/RUA_Survey.md), synced 2027-01-01, survey rev 214). "Abstract" marks entries whose numbers come from the abstract only. Corrections and additions are welcome by pull request.
