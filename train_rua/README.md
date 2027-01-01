# 🏋️ Train RUA: Training Methods, RL Design and Model-Side Architecture

How open Robot-Use Agents (RUAs) are trained: where the supervision comes from, how the RL recipes differ, which base models are used, and which architecture choices are trained into the weights. Efficiency and runtime design are in [Deploy RUA](../deploy_rua/README.md).

An RUA here is a general foundation model that produces the robot's actions itself at test time, through text poses, tool calls or code, in a multi-turn closed loop that reads new observations and execution receipts every turn. A trained RUA starts from a general VLM and is post-trained; it is not a VLA with a dedicated action head.

All numbers are self-reported by each paper unless stated otherwise. Benchmarks, harnesses and hardware differ across papers, so compare orders of magnitude, not decimals. Dates are the first arXiv version in 2026. `?` in a table means the value is not yet checked against the paper.

**Contents**

1. 🧩 [Method taxonomy](#1-method-taxonomy)
2. 📚 [Where the data comes from](#2-where-the-data-comes-from)
3. 🎯 [RL design](#3-rl-design)
4. 🧱 [Base models and continued pretraining](#4-base-models-and-continued-pretraining)
5. 🧠 [Model-side architecture](#5-model-side-architecture)
6. ✅ [Status of claims](#6-status-of-claims)
7. ❓ [Open questions and experiments worth running](#7-open-questions-and-experiments-worth-running)
8. 🗂️ [Index of trained RUAs](#8-index-of-trained-ruas)
9. 📎 [More trained works](#9-more-trained-works)

How the pieces fit: a general VLM, optionally given continued pretraining, is trained with SFT on one of five supervision sources, with RL, or with both.

```mermaid
flowchart TB
    B["🧠 General VLM<br/>Qwen, 2B–27B"] --> CPT["🧱 Continued pretraining<br/>SPAR, η0, MidRobo"]
    B --> SUP
    CPT --> SUP
    subgraph SUP["📚 Supervision sources"]
        direction LR
        S1["Teacher distillation<br/>Fast-RUA, AuroRUA, Guava, Second Nature"]
        S2["Privileged simulation scripts<br/>Datum, PodeRUA"]
        S3["Agent-synthesized environments<br/>RoMA, PRIME"]
        S4["Real-robot data<br/>SPAR"]
        S5["Failure-recovery data<br/>PodeRUA, Datum, Lento"]
    end
    SUP --> SFT["SFT"]
    SFT --> RL["🎯 RL<br/>multi-turn, group-relative advantage"]
    B -- "pure RL with curricula<br/>PEAR, Neso, RUA-R1, PRIME" --> RL
    SFT --> OUT["🤖 Trained RUA"]
    RL --> OUT
```

## 1. Method taxonomy

Every work gets two tags. The **exit** tag says where the action comes from at test time; the **method** tag says what makes the model or system better. A work gets one main method tag, for its most distinctive step; the other steps are described in its entry.

| Exit tag | Who produces the action at test time | Action form |
| --- | --- | --- |
| Direct action | The general model, every turn | Poses, deltas or trajectories as text or JSON |
| Tools & code | Code or tool calls written by the general model | Calls to perception and motion primitives |
| Orchestrated VLA | The agent plans and monitors; a VLA does the contact | The VLA is called as a skill |
| Offline program / policy | A program or policy the agent wrote or trained offline; no agent call at test time | Programs or learned policies |

| Method tag | Where the signal comes from | What changes |
| --- | --- | --- |
| Zero-training | Nothing; only the harness changes | Prompts, interfaces, tools |
| Demo SFT | Human demos or privileged simulation scripts | Model weights |
| Teacher distillation | Successful trajectories of a frontier or open agent | Model weights |
| Pure RL | Simulation reward, no demos; may add a curriculum or a privileged-teacher reward | Model weights |
| SFT then RL | Demos or distillation first, then simulation reward | Model weights |
| Continued pretraining | Large embodied data: real-robot trajectories, embodied QA | Model weights |
| Self-improvement | Cross-episode outcomes: simulator verdicts, real resets, VLM judges | Things outside the agent: skill libraries, memory, harness, programs, simulators, downstream policies |

Trained core works by method and exit:

| Method \ Exit | Direct action | Tools & code |
| --- | --- | --- |
| Demo SFT | Datum | Lento 1.0, PodeRUA |
| Teacher distillation | Second Nature | Guava, AuroRUA |
| Pure RL | PEAR, PEAR-Go, Neso, Robota-PD | RUA-R1, η0-RL, PRIME |
| SFT then RL | RoMA | CaPtain, Fast-RUA, PyRUA-Coder |
| Continued pretraining | SPAR, η0 | |

Every trained model falls in the first two exit columns. Orchestrated VLAs and offline programs appear only with zero-training and self-improvement. No self-improvement work updates the agent's own weights.

## 2. Where the data comes from

Demonstrations have three sources: distilled frontier or open agents, privileged simulation scripts, and real-robot data. Since late December, [Datum](https://arxiv.org/abs/2612.35146) and [PodeRUA](https://arxiv.org/abs/2612.45377) use no teacher model at all, and privileged information in RL enters only the reward.

- **Distilled teacher agents.** [Fast-RUA](https://arxiv.org/abs/2612.06021) uses 2,793 successful GPT-6 Astra trajectories; [PyRUA-Coder](https://arxiv.org/abs/2612.17172) uses Astra's successful trajectories on LIBERO and RoboDojo; [AuroRUA](https://arxiv.org/abs/2612.31345) uses about 2,800 GPT-6.1-Sol trajectories; [η0](https://arxiv.org/abs/2612.40976) switches to the open Kimi K3.1 Pro as teacher. [Guava](https://arxiv.org/abs/2606.18363) has GPT-5.4 collect 2,268 MuJoCo trajectories in the same harness the 4B student uses. Every trajectory costs a teacher call.
- **Privileged simulation scripts.** Datum uses scripts driven by simulator state: 6 skills cover 40 LIBERO tasks. PodeRUA writes one code engine per task cluster and fills the 2D points and 3D offsets of a code template from simulator ground truth. Neither uses human demos or a teacher model; data volume depends only on how many simulations are run, and the human cost moves to writing scripts.
- **Synthesized environments.** [RoMA](https://arxiv.org/abs/2611.41797) has a coding agent synthesize 5,000 SAPIEN environments, each with an automatic `check()`, then runs SFT and GRPO inside them. [PRIME](https://arxiv.org/abs/2612.33800) trains on 512 procedurally generated MuJoCo environments written by a coding agent and reviewed by humans.
- **Real-robot data.** [SPAR](https://arxiv.org/abs/2612.22941) uses about 500k real trajectories for continued pretraining. PodeRUA's real-robot version converts teleoperated demos into code the same way as in simulation and trains on them.
- **Failure recovery.** PodeRUA found that a model trained only on successes still tries to place after a missed grasp. It deliberately offsets grasps by 3.5–5.5 cm; that turn gets no loss but stays in context. Removing this data drops RoboDojo from 30.1% to 23.8%. Datum adds recovery examples after injected errors, [Lento 1.0](https://arxiv.org/abs/2612.18627) keeps failure-to-recovery transitions, and AuroRUA reruns from the root-cause turn of a failure. Of Guava's 2,268 trajectories, 714 are perturbation branches; with them the student scores 87.1%, without them 79.3%.

## 3. RL design

The RL skeleton has not changed: an episode is a multi-turn conversation, advantages are computed relative to the group, all tokens of an episode share one advantage, and groups that all succeed or all fail are dropped. What changed is the cold start and the reward. Interfaces and curricula replace demos, length and privileged teachers enter the reward, and compute fell to 1/4–1/17 of PEAR's.

| Work | Cold start | Reward | Group & advantage | Context | Compute |
| --- | --- | --- | --- | --- | --- |
| [PEAR](https://arxiv.org/abs/2611.18562) | Curriculum: 3 LIBERO suites → 4 suites → RoboDojo | Binary | Group-normalized (G ?) | Full history, capped at 256k | ~50k H100-equivalent hours |
| [Neso](https://arxiv.org/abs/2612.02557) | Tree curriculum; a learned subtask unlocks its parent | Verifiable progress | ? | Tightened in stages; stops when progress stalls | ~1,000 H100-eq hours (27B) |
| [PEAR-Go](https://arxiv.org/abs/2612.29072) | Atomic tasks, starting from mid-demo states | Binary; thinking beyond the per-turn budget is discounted | G=8, all-same groups dropped, no KL | At inference, drops thoughts and images of finished subtasks | 3k B200 hours |
| [Robota-PD](https://arxiv.org/abs/2612.46308) | Privileged teacher of the same family | Alignment reward when only the teacher succeeds; Boost when only the student succeeds | GRPO token mean, DAPO dynamic sampling | ? | Lite: 4.7k–6k+ GPU hours |
| [PRIME](https://arxiv.org/abs/2612.33800) | Code interface, no curriculum | Binary | G=8, divided by std; REINFORCE without clipping or KL; 32 mixed groups per step | ? | 32 H100 on 4 nodes, 100 steps |
| [RUA-R1](https://arxiv.org/abs/2612.41437) | The harness gives the first signal; frontier sampling at pass rates 0.10–0.85 | Task score in [0, 1]; progress of unfinished episodes capped at 0.5; −0.1 for overlong truncation | G=8, mean-centered without std; decoupled TIS + IcePop | Dynamically compressed to 48k | 11,000 H100 hours |
| [η0-RL](https://arxiv.org/abs/2612.45317) | Pauses tasks at 0% pass rate; keeps pass rate at 50–60% | Binary plus a safety veto; up to −0.10 for length when a group has several successes | G=8, 64 mixed groups per update, asynchronous up to 4 steps stale | Compressed several times | Not reported |
| [CaPtain](https://arxiv.org/abs/2610.40799) | SFT on ~26k synthetic trajectories | Success 1, false completion −0.3, budget exhausted −0.1; a physics critic assigns credit per request | ? | ? | RL 1.3k + SFT 120 H100 hours |
| [Fast-RUA](https://arxiv.org/abs/2612.06021) | SFT on Astra trajectories with short reasoning | Binary | ? | ? | ? |
| [PyRUA-Coder](https://arxiv.org/abs/2612.17172) | Residual context distillation from Astra trajectories | Binary | GRPO + score centering | ? | ~12,000 H100-eq hours |
| [Datum](https://arxiv.org/abs/2612.35146) | SFT on scripted demos | Binary | G=8, 16 mixed groups per update | Current observation only | SFT 37.5, total 130.1 H100-eq hours |
| [SPAR](https://arxiv.org/abs/2612.22941) | Continued pretraining plus joint SFT | Binary termination plus multi-stage progress; an increment only when progress reaches a new high | ? | ? | ? |
| [RoMA](https://arxiv.org/abs/2611.41797) | SFT on agent solution trajectories | Binary, from `check()` | GRPO | ? | ? |
| [Ora](https://arxiv.org/abs/2612.49210) (VLA, for comparison) | 13.5k-hour mid-training plus agentic DAgger | Task verifier score in [0, 1]; no reward on text | Dr. GRPO, G=16 | 1M-token window | 200 updates on 240 H200 |

Patterns:

- **Cold start.** Direct RL on small models does not work. Datum trained a 4B model the PEAR way and got 4 successes in 1,952 attempts. The current fix is to give a signal before RL: change the interface (code instead of poses, [§5](#5-model-side-architecture)), use a curriculum, or do scripted-demo SFT.
- **Fewer wasted rollouts.** [GoodRUA](https://arxiv.org/abs/2612.44628) allocates rollouts by layout and adds corrective on-policy distillation: informative groups rise from 17.9% to 51.0%. [RoboX](https://arxiv.org/abs/2612.46910)'s scaffold cuts all-fail groups from 24.4% (Claude Code) to 5.3%.
- **Privileged information only in the reward.** Robota-PD's teacher, CaPtain's physics critic and Neso's progress all use simulator privileges, and none is needed at test time.
- **On-policy distillation vs online RL.** [Robo-MOPD](https://arxiv.org/abs/2611.30997)'s on-policy distillation beats online RL by 13.0 points on LIBERO-10; an [OPD small planner](https://arxiv.org/abs/2612.03077) beats offline SFT by 7.75 points; AuroRUA's rerun-from-failure fine-tuning beats GRPO from the same SFT start. In [RoboLesson](https://arxiv.org/abs/2612.50057), from the same starting checkpoint, one more round of SFT on reference-program data reaches 75/131 in 7 h on 32 H200, while RL reaches 66/131 in 23.4 h on 64 H200 plus 8 A100.
- **Hierarchical RL.** [Neso-Flash](https://arxiv.org/abs/2612.49170) starts from Neso-27B: inside one model a Thinker spawns a non-thinking Actor. Each motion is rewarded by its progress gain, the Thinker is credited per delegation and the Actor per call, trajectory-level and role-level group-normalized advantages are added, and forked trajectories share one prefix tree in training. It trains only on LIBERO-Spatial and reports no ablation of hierarchical against flat RL.
- **Length in the reward.** PEAR-Go discounts thinking beyond a per-turn budget and generates 78% fewer tokens per episode; [FlashRobo](https://arxiv.org/abs/2612.36461) continues PEAR with a length-aware reward, cutting tokens per episode to 0.66× with +4.4 points on average; η0-RL trains low / medium / xhigh reasoning-effort groups.

## 4. Base models and continued pretraining

- **Base models.** Almost all start from Qwen. RL routes default to 27B (Qwen3.8); 4B–9B (Qwen3.5) mostly go through SFT; PodeRUA uses the 2B RynnBrain. Only [JevBot](https://arxiv.org/abs/2612.38446) (a linear head) and [Unified-RUA](https://arxiv.org/abs/2612.16356) (reserved tokens) change the output layer; PyRUA-Coder freezes the vision encoder.
- **Effect of continued pretraining.** η0's CPT adds about 3 points over SFT alone; [MidRobo](https://arxiv.org/abs/2612.43021) mid-trains on 4.45B tokens of code compiled from public logs of 50 embodiments, then SFT, and gains only 1.5 points on LIBERO, with RoboDojo full set unchanged. SPAR is the only work that uses a large volume of real trajectories for CPT (two embodied CPT stages, about 45B robot and VLM tokens). On the VLA side of the boundary, [Ora](https://arxiv.org/abs/2612.49210) also starts from a general VLM (Qwen3.5-9B) but mid-trains on 13.5k hours of robot data, about 96% real bimanual teleoperation. None of the RUA works reproduces the gap of π1's backbone ablation, where a purpose-trained backbone beat an off-the-shelf Qwen3-VL at 9.8 vs 3.4 long-horizon successes per hour.

## 5. Model-side architecture

Action representation is part of the interface, but it decides whether RL can start at all, so it belongs with training.

**Five ways to decode an action**

| Form | Works |
| --- | --- |
| Text poses or deltas | PEAR, Datum, SPAR, and [WoRV-0](https://arxiv.org/abs/2612.47164)'s Adaptive Keypose |
| JSON tool calls | RUA-R1, Fast-RUA, Robota-PD-Lite |
| Code | PRIME, η0-RL, CaPtain, PyRUA-Coder, Lento |
| Reserved tokens, one trajectory per call | Unified-RUA (a 0.4 s trajectory per output, LIBERO 95.4%) |
| Classification head, no text | JevBot (answers 8 multiple-choice questions in one forward pass to get keyframes) |
| Trajectory read from hidden states | [PreMo](https://arxiv.org/abs/2612.47921) (a B-spline path decoded from the frozen VLM in one prefill pass; a light geometric policy adds detail; +8.8 points on LIBERO, −54% time to success, abstract only) |
| Learned action codebook (VLA boundary) | [Ora](https://arxiv.org/abs/2612.49210) (every 5 action steps → 5 FSQ tokens from 4,096 codes, interleaved with text in one multi-turn stream; no action expert, planner or tool layer) |

- **Code vs poses.** Same base, only the interface changed: PRIME's base gets 1.6% with poses and 19.0% with code, and under the pose interface each RL step takes about 400 minutes.
- **Let the harness do geometry.** PodeRUA's 2B model only outputs 2D image points and 3D offsets (from the visible surface point to where the gripper should make contact, e.g. 3.5 cm below a cup rim); back-projection and IK are done by 9 deterministic primitives (about 230 lines). Removing the offset drops RoboDojo from 30.1% to 11.6%. This split is also what lets the training data be generated from simulator ground truth.
- **Code history as memory.** PodeRUA keeps variables across turns in the code session. Removing the code history drops RoboDojo from 30.1% to 16.8%, and memory-type tasks from 52.7% to 23.3%.
- **Thinking: trained shorter, or routed.** Reasoning per decision keeps shrinking: PEAR about 3.23k thinking tokens → FlashRobo median 454 → Fast-RUA 100–300 tokens per response → Lento writes no explicit chain of thought → JevBot generates no tokens. PyRUA-Coder writes comments instead of thinking (18–45× fewer tokens). Unified-RUA skips thinking on 88% of turns, and removing the thinking router costs only 0.6 points. Two December designs separate thinking from acting inside one model. Neso-Flash's Thinker spawns a non-thinking Actor: 4.17× action throughput and 164.86 vs 789.64 tokens per action on LIBERO. [Second Nature](https://arxiv.org/abs/2612.47702) trains a LoRA habit mode (r=64) on its own successful thinking-mode episodes, then distills its thinking mode into it on-policy; a proprioceptive monitor switches back to thinking on backtracking, oscillation or a re-opened gripper. On held-out LIBERO initial states the habit mode gets 84.7% against 83.7% with full reasoning, with median episode time 162.9→10.8 s; on counterfactual new goals it gets 33.5% against 48.0%, because a strong habit overrides the new goal.
- **Where Ora sits.** Ora keeps the RUA's multi-turn conversation and text reasoning, but its actions come from a learned codebook, so under our definition it is a VLA. It is the closest VLA to an RUA and the clearest reference for what an action-native backbone buys: 58.1 ms per step, but 53.5% on RoboDojo-RC real-robot tasks against 97.3% for GPT-6.2 Astra with Codex.

## 6. Status of claims

| Claim | Status | Key evidence |
| --- | --- | --- |
| Open post-training can approach frontier models | Partly holds | On short real-robot tasks RUA-R1 ties Astra in the same harness (41/50 vs 40/50), and several models beat Astra's zero-shot LIBERO results. But the same-harness 9-benchmark simulation mean still trails by about 17 points, the RoboDojo gap is larger, and most high LIBERO scores come from training on LIBERO. |
| Robot training does not hurt general ability | Partly holds | Pure RL repeatedly shows no drop: PEAR no measurable drop on nine benchmarks, η0-RL 74.17→75.44 on 7, RUA-R1 81.82→81.96, PRIME all within 2.3 points on 9. SFT routes do drop: Datum 70.4→67.9 after RL (ERQA 50.0→46.5), Fast-RUA ERQA 68.5→64.3, SPAR −44.4 points on pointing when trained on actions only. |
| Text actions are more robust to task changes | Partly holds | On LIBERO-Pro task changes η0 reaches 81.0% against 0.0–0.8% for three published VLAs, but with only 5 runs per variant. [WAM Beats VLA](https://arxiv.org/abs/2612.41454) shows in a same-data controlled comparison that video supervision alone also brings robustness, so the text-action effect is still mixed with data and objective. |
| Reasoning contributes to control | Not established | SPAR is slightly worse with thinking on (LIBERO 99.15%, LIBERO-Pro 78.11%); JevBot works on RLBench without generating text; removing Unified-RUA's thinking router costs 0.6 points. |

## 7. Open questions and experiments worth running

1. **Do text actions help by themselves?** Same base, same data: text actions vs a continuous action head, compared on task-change robustness and general ability, following WAM Beats VLA's controlled design. Keep the vision encoder fixed when swapping backbones.
2. **Generalization to held-out tasks.** Fix a set of tasks never used for development or training and report the cost per success with confidence intervals. RoboDojo's new rules and PRIME's fully held-out evaluation are starting points; today only PRIME and RoMA evaluate fully held out.
3. **Is reasoning used by the action?** On tasks that need a plan first, compare thinking on and off at the same token budget; edit the target object inside the reasoning and check whether the action follows.
4. **An action-native backbone for RUA.** Repeat π1's backbone ablation on a post-trained RUA with matched robot samples, e.g. from action-centric bases such as FAR-1 or ORIGIN-0.
5. **Cheaper supervision.** Privileged scripts (Datum, PodeRUA) and synthesized environments (RoMA, PRIME) remove teacher calls; what is missing is a comparison against teacher distillation at the same data budget and on held-out tasks.

## 8. Index of trained RUAs

Core trained works, sorted by date. Org names are shortened; "Weights" means released checkpoints as of 2026-12-31.

| Work | Date | Org | Base | Exit | Method | One line | Weights |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [Guava](https://arxiv.org/abs/2606.18363) | 06-16 | UMD, UIUC, Amazon FAR et al. | Qwen3.5-4B | Tools & code | Teacher distillation | GPT-5.4 distilled into 4B through one harness; own benchmark 22.2→87.1% (teacher 90.4%), 0.587 s per call | Yes |
| [CaPtain](https://arxiv.org/abs/2610.40799) | 10-29 | CUHK MMLab | Qwen3.5-4B | Tools & code | SFT then RL | Physics critic assigns credit per request; held-out LIBERO 0→73.8% | Yes |
| [PEAR](https://arxiv.org/abs/2611.18562) | 11-13 | MIT, UC Berkeley, Inco AI | Qwen3.8-27B | Direct action | Pure RL | First demo-free simulation RL; LIBERO 1.6→74.4%, real YAM 18/30 | Unconfirmed |
| [RoMA](https://arxiv.org/abs/2611.41797) | 11-30 | NTU MMLab (?) | Qwen3.8-27B | Direct action (?) | SFT then RL | Agent-synthesized environments; 100→5,000 envs lifts LIBERO-Pro 11.07→56.07% | Yes |
| [Neso](https://arxiv.org/abs/2612.02557) | 12-01 | MolinX | Qwen3.8-27B, 4B | Direct action | Pure RL | Tree-curriculum RL, then distilled to 4B; LIBERO-Spatial 0.2→70.6% | Yes |
| [Fast-RUA](https://arxiv.org/abs/2612.06021) | 12-03 | RobotEra, Tsinghua et al. | Qwen 27B | Tools & code | SFT then RL | Frontier trajectories compressed to short reasoning, then RL; LIBERO 88.76%, under 1 s per turn | Yes |
| [PyRUA-Coder](https://arxiv.org/abs/2612.17172) | 12-10 | PKU, Impossible Inc. | Qwen3.8-27B | Tools & code | SFT then RL | Comments instead of thinking; 18–45× fewer tokens, RoboTwin 2.0 57.1% | Not seen |
| [Lento 1.0](https://arxiv.org/abs/2612.18627) | 12-11 | Tsinghua, RLinf | Qwen3.8-27B | Tools & code | Demo SFT | Minimal-complete interface, SFT only; LIBERO 84.87%, real FR3 33/40 (Astra 39/40) | Yes |
| [SPAR](https://arxiv.org/abs/2612.22941) | 12-14 | Meituan | Qwen3.5-9B | Direct action | Continued pretraining | CPT on ~500k real trajectories; LIBERO 99.55%, 92 ms per step in sim | Yes |
| [PEAR-Go](https://arxiv.org/abs/2612.29072) | 12-17 | NUS | Qwen3.8-27B | Direct action | Pure RL | Atomic tasks plus a thinking-budget reward; LIBERO 76.5%, 78% fewer tokens | Yes |
| [AuroRUA](https://arxiv.org/abs/2612.31345) | 12-18 | NTU S-Lab, ACE Robotics | Qwen3.8-27B | Tools & code | Teacher distillation | Reflective fine-tuning from the root-cause turn; LIBERO-PRO 80.9%, 3.1 s per response | Yes |
| [Datum](https://arxiv.org/abs/2612.35146) | 12-21 | HKU, PKU, NTU, SYSU | Qwen3.5-4B | Direct action | Demo SFT | Small model, scripted simulation demos only; LIBERO 74.3% SFT, 80.6% with RL | Yes |
| [PRIME](https://arxiv.org/abs/2612.33800) | 12-21 | UMass Amherst et al. | Qwen3.8-27B | Tools & code | Pure RL | RL in 512 procedural environments, all benchmarks held out; LIBERO 19.0→56.5% | Not seen |
| [RUA-R1](https://arxiv.org/abs/2612.41437) | 12-24 | Tsinghua, RLinf | Qwen3.8-27B | Tools & code | Pure RL | Joint RL across 7 simulators; real robot 41/50 vs Astra 40/50 | Yes |
| [η0](https://arxiv.org/abs/2612.40976) | 12-24 | Fudan OpenMOSS | Qwen3.8-27B Base | Direct action | Continued pretraining | Embodied CPT, then distill an open teacher; beats teacher Kimi on LIBERO 88.5 vs 64.0% | Not seen |
| [η0-RL](https://arxiv.org/abs/2612.45317) | 12-28 | OpenMOSS | Qwen3.8-27B | Tools & code | Pure RL | RLVR inside five coding harnesses; 438 tasks 11.2→79.3% | Not seen |
| [PodeRUA](https://arxiv.org/abs/2612.45377) | 12-28 | MSU, Cisco, IBM Research | RynnBrain1.1-2B | Tools & code | Demo SFT | Code demos from simulator ground truth, no frontier model; LIBERO 90.2%, RoboDojo 30.08% | Not seen |
| [Robota-PD](https://arxiv.org/abs/2612.46308) | 12-29 | NVIDIA | Qwen3.8-27B | Direct action | Pure RL | Privileged teacher enters only the reward; Lite LIBERO four suites 71.3% | Not seen |
| [Second Nature](https://arxiv.org/abs/2612.47702) | 12-30 | AgiBot, ZJU, Tsinghua, PKU et al. | Qwen3.8-27B-PEAR + LoRA | Direct action | Teacher distillation | Own thinking mode distilled into a no-reasoning habit mode; LIBERO 84.7% vs 83.7%, 15× faster | Not yet |

## 9. More trained works

One line each, newest first within a group.

**Demo SFT**

- [TaskJev](https://arxiv.org/abs/2612.50648) · 12-31 · Orchestrated VLA · A streaming verifier trained on existing manipulation data replaces periodic VLM polling; +58.3% relative success on a real Piper (abstract).
- [RoboLesson](https://arxiv.org/abs/2612.50057) · 12-31 · Tools & code · An automatic curriculum loop: diagnose weaknesses, generate scenes, produce data with privileged reference programs, run SFT, re-evaluate; Qwen3.6-35B 16.79→64.12% after three rounds on the authors' 131 tasks, simulation only.
- [PreMo](https://arxiv.org/abs/2612.47921) · 12-30 · Direct action · Reads a B-spline trajectory from frozen VLM hidden states; LIBERO +8.8 points over the text agent on the same VLM, real robot 93.3% on 4 tasks (abstract).
- [WoRV-0](https://arxiv.org/abs/2612.47164) · 12-29 · Direct action · 26K behavior-tree expert demos with memory annotations; RoboMME 93.1%, but all three eval domains are in the training data.
- [S²Ctrl](https://arxiv.org/abs/2612.45130) · 12-28 · Orchestrated VLA · A VLM looks ahead asynchronously and a 1.71M-parameter module decides whether to steer the VLA; π0.5 +3.31 points on average.
- [Talk2Switch / SHINE](https://arxiv.org/abs/2612.37610) · 12-22 · Orchestrated VLA · Change the task by voice without resetting; an agent directs a fine-tuned π0.5; +63.83 points on LIBERO-Goal-Switch instruction success.
- [Emerge-Harness](https://arxiv.org/abs/2612.22178) · 12-14 · Orchestrated VLA · One LoRA VLA expert per skill, scheduled by a frozen GPT-6.1 Sol; real robot 96/100, π0.5 87/100.
- [Unified-RUA](https://arxiv.org/abs/2612.16356) · 12-10 · Direct action · Reserved tokens output a 0.4 s trajectory in one call; LIBERO 95.4%.
- [MIRA](https://arxiv.org/abs/2612.08595) · 12-05 · Orchestrated VLA · S1 predicts progress and triggers deliberation; S2 is a fine-tuned 4B; RoboCasa365 45.5%, π0.5 16.9%.
- [Genie Master-Harness](https://arxiv.org/abs/2612.06958) · 12-04 · Orchestrated VLA · Codex schedules a steerable fine-tuned π0.5; 6 real tasks 78.67%, dual-system baseline 38.83%.

**Teacher distillation**

- [LazyRUA](https://arxiv.org/abs/2612.42814) · 12-26 · Tools & code · Distills a frozen planner into a 146k-parameter continuation controller; planner calls −26.3%.
- [NetScribe](https://arxiv.org/abs/2612.40615) · 12-23 · Offline program / policy · A VLM writes policy-network weights in one pass, supervised by verified expert networks; unseen tasks 18.5% vs 5.5% for fine-tuned π0.5, simulation only.
- [OPD small planner](https://arxiv.org/abs/2612.03077) · 12-02 · Orchestrated VLA · A 4B planner distills an open 27B teacher on-policy and calls a frozen VLA; LIBERO-Pro 65.1%.
- [Robo-MOPD](https://arxiv.org/abs/2611.30997) · 11-23 · Tools & code · Multi-teacher on-policy distillation into 9B; LIBERO-PRO 72.9%.

**Pure RL**

- [Neso-Flash](https://arxiv.org/abs/2612.49170) · 12-30 · Direct action · Thinker–Actor inside one 27B model, hierarchical RL from Neso-27B on LIBERO-Spatial only; 4.17× action throughput, 9 LIBERO variants 54.3% vs 50.2% for Neso, no ablations.
- [RoboX](https://arxiv.org/abs/2612.46910) · 12-29 · Direct action · Mainly a scaffold for frozen Astra; RL trains one 125B MoE; unseen-category tasks 36.8→44.1%.
- [FlashRobo](https://arxiv.org/abs/2612.36461) · 12-22 · Direct action · Continues PEAR with a length-aware reward; tokens per episode 0.66×, +4.4 points on average.
- [Fast Monitor, Slow Agent](https://arxiv.org/abs/2612.26338) · 12-16 · Tools & code · GRPO trains a staged monitor that decides when to interrupt a code policy; offline recall 19.82→96.40%.
- [Phycoder](https://arxiv.org/abs/2612.15470) · 12-09 · Tools & code · Writes 6-DoF motion-block code with per-turn credit from state alignment; LIBERO 75.0%.
- [InSync](https://arxiv.org/abs/2612.04415) · 12-01 · Orchestrated VLA · A world-state verifier rewards before and after execution; up to 4.5× GRPO's training efficiency (abstract).

**SFT then RL**

- [GoodRUA](https://arxiv.org/abs/2612.44628) · 12-28 · Tools & code · From Fast-RUA's SFT start, LIBERO 98.50% at the same RL steps.
- [JevBot](https://arxiv.org/abs/2612.38446) · 12-23 · Direct action · One forward pass answers 8 multiple-choice questions to get keyframes, no text; real pick-and-hold 100/120, no baseline.
- [Native-RUA](https://arxiv.org/abs/2612.28879) · 12-17 · Tools & code · CPT, then demos converted to code plus multi-teacher SFT, then GRPO; one model per benchmark, RoboDojo 51.3%.
- [TurboRUA](https://arxiv.org/abs/2612.21840) · 12-14 · Direct action · No external tools; reward is progress plus efficiency; LIBERO 74.7%.
- [FlashRUA](https://arxiv.org/abs/2612.13580) · 12-08 · Direct action · Mostly a frozen model plus an action queue; a 7B trained only on Hanoi, held-out layouts 0→83.3%.
- [RoboHarness-RL](https://arxiv.org/abs/2611.32016) · 11-24 · Tools & code · A 9B learns the teacher's successes, then multi-turn RL; LIBERO-Pro 57.8→73.3%.
- [EmbodyAgent](https://arxiv.org/abs/2611.26196) · 11-19 · Tools & code · A 9B writes Python for a 7-D end effector, with penalties for runtime errors; held-out states 0→14→84/100.
- [AgenticRoboRL](https://arxiv.org/abs/2610.28589) · 10-20 · Orchestrated VLA · Post-trains a 9B planner across harnesses; LIBERO-PRO 18.1→71.0%.

**Continued pretraining**

- [MidRobo](https://arxiv.org/abs/2612.43021) · 12-26 · Tools & code · Compiles public logs of 50 embodiments into 4.45B tokens of code for mid-training.
- [Kairos 3.2](https://arxiv.org/abs/2612.00978) · 12-01 · Orchestrated VLA · An agent-steerable WAM pretrained on 200k hours; 1.09 agent calls per episode.

---

Maintained alongside our Chinese RUA survey ([mirror](../rua_survey/RUA_Survey.md), synced 2027-01-01, survey rev 214). "Abstract" marks entries whose numbers come from the abstract only. Corrections and additions are welcome by pull request.
