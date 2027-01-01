# 🤖 Wow-RUA

**Robot-Use Agents: how they are trained, how they are made fast, and where they are heading.**

A Robot-Use Agent (RUA) is a general foundation model that operates a robot itself. At test time the actions come from the model, as text poses, tool calls or code, in a multi-turn loop that reads new observations and execution receipts every turn. It is the third paradigm next to VLAs (a VLM trained on robot data to output actions through an action head or action tokens) and WAMs (video generation models that predict the future together with actions).

This repository follows RUAs along four axes: **training methods, RL design, efficiency, and architecture**. It started as a fork of [awesome-rua-vla-wam](https://github.com/DravenALG/awesome-rua-vla-wam); that list is kept unchanged in [awesome-rua-vla-wam.md](awesome-rua-vla-wam.md).

| Page | What it holds |
| --- | --- |
| 🏋️ [Train RUA](train_rua/README.md) | Training methods, data sources, RL recipes, base models, model-side architecture |
| ⚡ [Deploy RUA](deploy_rua/README.md) | Latency, faster calls, fewer calls, runtime architecture, real-time tasks |
| 📖 [RUA 综述](rua_survey/RUA_Survey.md) | Our full survey in Chinese: core works with cards, the archive, claim status, evaluation |
| 📚 [awesome-rua-vla-wam.md](awesome-rua-vla-wam.md) | The upstream list (RUA, VLA, WAM, policies, datasets, benchmarks), synced from upstream |

Numbers are self-reported by each paper unless noted. Status as of 2027-01-01.

## 📌 Where the field stands

- **Single-step real tasks work; multi-step and dynamic tasks do not.** [PhAIL](https://arxiv.org/abs/2612.16633) measures GPT-6.2 Astra at 81.1% on real-robot tasks drawn from DROID instructions, above every VLA and WAM it tested. On multi-step tasks every system is at or below 37%.
- **The harness matters as much as the model.** The same GPT-6 Astra goes from 22.48% to 71.74% on RoboDojo with a better harness ([HERON-WorldRUA](https://arxiv.org/abs/2612.29099)); in one harness, moving from GPT-6 to GPT-6.3 Astra goes from 29.6% to 88.9% ([Robo-Pi](https://arxiv.org/abs/2612.38661)). The stronger the model, the smaller the interface gain.
- **Open post-training is catching up on short real tasks.** [RUA-R1](https://arxiv.org/abs/2612.41437) ties Astra in the same harness on real robots (41/50 vs 40/50), but trails by about 17 points on the same-harness simulation mean, and most high scores come from benchmarks the model was trained on.
- **In-loop RUAs cannot do dynamic tasks yet.** When the simulator keeps running while the model thinks, GPT-6.2 Astra drops from 9.77% to 1.46% on [RUABench](https://arxiv.org/abs/2612.25287).

## 🗺️ How the field developed

GPT-6 Astra's release on 2026-09-03 started the field. The topics since then ran harness → controlled studies and post-training → speed → cheaper training, with products and competitions alongside.

```mermaid
timeline
    title Robot-Use Agents, 2022 to 2026
    section Before GPT-6 Astra
        2022–2025 : Prehistory · SayCan, Code as Policies, VoxPoser : humans write the skills, the LLM picks them
        2026-03 to 08 : Groundwork · CaP-X, ENPIRE, RoboDojo, Harness VLA : code policies benchmarked, agents orchestrate VLAs
    section After GPT-6 Astra
        2026-09 : Trigger · GPT-6 Astra, Show-Harness, Robo-Harness K1 : zero-shot arm control becomes consensus
        2026-10 : Frozen model plus harness · OpenRUA, Astranomy, COAP : 80–99% on benchmarks, CaPtain is the first open post-training
        2026-11 : Controlled studies and post-training · AMP1, JustRUA, X-Harness : PEAR learns direct control with simulation RL
        2026-12 early : Speed and local deployment · Fast-RUA, PyRUA-Coder, Lento, SPAR : 0.1–1 s per step
        2026-12 late : Comparison and cheaper training · π1, PEAR-Go, Datum, RUA-R1 : cheaper RL and cold start, asynchronous execution
    section In parallel
        2026-10 to 12 : Products and competitions · Gemini 4 Argon for Robotics, Robocurve : BEHAVIOR 2026 and PhyRC 2027 won by frozen models with offline programs
```

## 🧭 Directions by axis

```mermaid
mindmap
  root((🤖 Robot-Use Agents))
    🏋️ Training methods
      Supervision without teacher calls
      Failure-recovery data
      Continued pretraining, +1.5–3 points so far
      Action-native backbones, the open bet
    🎯 RL design
      Converged multi-turn recipe
      Cold start through interface and curricula
      Privileged information only in the reward
      Thinking budgets in the reward
      On-policy distillation as a rival to RL
    ⚡ Efficiency
      Shorter or no reasoning
      Pruned vocabulary, quantization, speculative decoding
      Distill or prune for local models
      Fewer calls per episode
    🏗️ Architecture
      Action form decides trainability
      Harness does the geometry
      Overlap thinking and acting
      Fast loops below the model
      Agent moves out of the fast loop
```

### 🏋️ 1. Training methods

**📍 Where it stands**

- Supervision comes from five sources: distilled frontier or open agents, privileged simulation scripts, agent-synthesized environments, real-robot data, and deliberately generated failure-recovery data.
- The teacher model is being removed. [Datum](https://arxiv.org/abs/2612.35146) and [PodeRUA](https://arxiv.org/abs/2612.45377) generate demonstrations from simulator ground truth; PodeRUA's 2B model reaches 90.2% on LIBERO without calling a frontier model.
- Continued pretraining on embodied data adds only about 1.5–3 points so far ([η0](https://arxiv.org/abs/2612.40976), [MidRobo](https://arxiv.org/abs/2612.43021)).

**🔭 Where it is heading**

- Supervision that scales with simulation rather than with teacher calls or human demos.
- Recovery data as a first-class ingredient: removing it drops PodeRUA on RoboDojo from 30.1% to 23.8%.
- Action-native backbones are the open bet. In π1's ablation a purpose-trained backbone reaches 9.8 long-horizon successes per hour against 3.4 for an off-the-shelf Qwen3-VL; no RUA work has repeated that comparison.

**❓ Open question:** do text actions help by themselves? Compare them with a continuous action head on the same base and the same data. → [Train RUA §2, §4](train_rua/README.md#2-where-the-data-comes-from)

### 🎯 2. RL design

**📍 Where it stands**

- The recipe has converged: an episode is a multi-turn conversation, advantages are group-relative, all tokens of an episode share one advantage, and groups that all succeed or all fail are dropped.
- Compute fell from about 50k H100-equivalent hours ([PEAR](https://arxiv.org/abs/2611.18562)) to 3k–11k GPU hours.
- Pure RL keeps general ability (four cases with no measurable drop); SFT routes lose some (Datum's ERQA 50.0→46.5).

**🔭 Where it is heading**

- Cold start through the interface and curricula instead of demos. Direct RL on a 4B model, run the PEAR way, succeeded 4 times in 1,952 attempts; code interfaces, curricula and scripted SFT fix this.
- Privileged information only in the reward (Robota-PD's teacher, CaPtain's physics critic, Neso's progress), never needed at test time.
- Fewer wasted rollouts: [GoodRUA](https://arxiv.org/abs/2612.44628) raises informative groups from 17.9% to 51.0%.
- Thinking budgets in the reward: [PEAR-Go](https://arxiv.org/abs/2612.29072) generates 78% fewer tokens per episode.
- On-policy distillation as a competitor to RL: [Robo-MOPD](https://arxiv.org/abs/2611.30997) beats online RL by 13.0 points on LIBERO-10.

**❓ Open question:** generalization to held-out tasks. Only PRIME and RoMA evaluate fully held out. → [Train RUA §3](train_rua/README.md#3-rl-design)

### ⚡ 3. Efficiency

**📍 Where it stands**

- Frontier models take 5–45 s per call; trained open RUAs take 0.09–1 s per step; π0.5 at 60 Hz takes 9.64 ms per call.
- Counted per episode, the 2B PodeRUA already spends less model time than an unaccelerated π0.5 (0.6 vs 4.1 s).

**🔭 Where it is heading**

- Shorter or no reasoning: about 3.23k thinking tokens per decision in PEAR, a median of 454 in FlashRobo, none in Lento and JevBot.
- LLM serving techniques applied to robots. PodeRUA cuts a turn from 1.17 to 0.22 s with a pruned output vocabulary, 8-bit weights and template speculative decoding. [Guava](https://arxiv.org/abs/2606.18363)'s distilled 4B takes 0.587 s per call against 4.168 s for its API teacher.
- Fewer calls per episode:
  - action chunks: [GPT-Policy](https://arxiv.org/abs/2609.19138) needs 43.5 decisions per episode instead of 81.4;
  - less frequent review: [FastHarness](https://arxiv.org/abs/2610.31427) cuts tokens per episode from 1.83M to 0.93M;
  - delegating contact to a policy: [EBench](https://arxiv.org/abs/2610.35832) cuts cost per success from USD 16.82 to 4.99.

**❓ Open question:** matched comparisons. PodeRUA vs π0.5 rests on one paper and an unaccelerated baseline. → [Deploy RUA §2–4](deploy_rua/README.md#2-latency-at-a-glance)

### 🏗️ 4. Architecture

**🧠 Model side**

- The action form decides whether training starts at all. With the same base, PRIME gets 1.6% with poses and 19.0% with code.
- Let the harness do geometry. PodeRUA's model outputs only 2D points and 3D offsets; without the offsets, RoboDojo drops from 30.1% to 11.6%.
- The boundary with VLAs is blurring. [Ora](https://arxiv.org/abs/2612.49210) keeps multi-turn text reasoning but emits learned action tokens, at 58.1 ms per step. Reserved tokens ([Unified-RUA](https://arxiv.org/abs/2612.16356)) and classification heads ([JevBot](https://arxiv.org/abs/2612.38446)) sit in between.

**⚙️ Runtime side**

- Overlap thinking with acting. [AsyncRUA](https://arxiv.org/abs/2612.35234) cuts each idle gap from 170.5 to 8.0 ms. [ACAP](https://arxiv.org/abs/2611.31205) splits one robot into asynchronous coding agents and cuts real-robot time by 28.2%.
- Keep the fast loops below the model. [ForceHarness](https://arxiv.org/abs/2611.21099) runs force control at 1 kHz under a frozen Astra, which goes from 2/60 to 54/60 on six real force tasks. [LiveRUA](https://arxiv.org/abs/2612.34811) brakes 156.8 ms after a trigger.
- Move the agent out of the fast loop. [TSAF](https://arxiv.org/abs/2612.32909) distills the agent into a visuomotor policy that scores 75% / 65% / 45% on three real dynamic tasks; the same agent in direct control scores 0%.

**🔭 Where it is heading:** run programs first and call the model only when they fail, with a fast controller always online.

**❓ Open question:** on the same tasks, with the simulator not paused, compare a fully online agent, offline programs, and programs that call the agent on failure. → [Train RUA §5](train_rua/README.md#5-model-side-architecture), [Deploy RUA §5–6](deploy_rua/README.md#5-runtime-architecture)

## 🔄 Keeping in sync

📖 **Survey.** The online survey is the source. `rua_survey/RUA_Survey.md` is re-exported with the script in `rua_survey/sync/`; see [its README](rua_survey/sync/README.md). Train RUA follows survey section 4.1 and Deploy RUA follows section 4.3.

📚 **Upstream.** `awesome-rua-vla-wam.md` is a verbatim copy of the upstream README. To sync, overwrite it with the latest upstream README; never merge upstream into this README.

```bash
git fetch https://github.com/DravenALG/awesome-rua-vla-wam main
```

```bash
git show FETCH_HEAD:README.md > awesome-rua-vla-wam.md
```

Then check the new RUA entries against the survey and add the missing ones there.

## 🙏 Acknowledgements

Built on [awesome-rua-vla-wam](https://github.com/DravenALG/awesome-rua-vla-wam) and its contributors. The directions and numbers here come from our survey.
