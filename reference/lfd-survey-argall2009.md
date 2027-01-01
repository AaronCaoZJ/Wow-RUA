# A survey of robot learning from demonstration

- **作者与机构**:Brenna D. Argall、Sonia Chernova、Manuela Veloso、Brett Browning;Carnegie Mellon University 的 Robotics Institute(Argall、Browning)与 Computer Science Department(Chernova、Veloso)
- **时间**:2009 年;Robotics and Autonomous Systems 57 卷,469–483 页(2008-11-25 在线发表)
- **链接**:[DOI](https://doi.org/10.1016/j.robot.2008.10.024) · 未收录 PDF(出版社版权)
- **规模**:15 页,正文约 1.2 万词,引用 105 篇;被引 4,342(OpenAlex,2027-01-01)
- **类型**:综述

## 一句话

一篇把「建立分类结构」当作主要贡献的 LfD 综述。核心写法是两棵分类树:每个节点标注对应节号,每条边写出划分所用的问题,图本身就是正文目录。

## 全文结构

| 部分 | 做什么 | 篇幅 |
| --- | --- | --- |
| 1 Introduction | 动机;形式化定义(S、A、T、Z、M、π、D);术语与相关综述 | 约 12% |
| 2 Design choices | 用搬箱子例子讲三类设计选择:示教方式(示教者、批量或交互)、问题空间连续性、策略推导与性能(含数据集局限) | 约 12% |
| 3 Gathering examples | 按 embodiment / record 两个映射把数据来源分成 4 类,3.4 收例外 | 约 25% |
| 4 Deriving a policy | 按「学到什么」分成 mapping function、system model、plans | 约 25% |
| 5 Limitations of the demonstration dataset | 两个局限(未示教状态、低质量数据),各配两种对策 | 约 13% |
| 6 Future directions | 6 个方向 | 约 10% |
| 7 Conclusion | 三段复述 | 约 3% |

## 分类原则

先把 LfD 切成两个阶段:收集示例、从示例推导策略,分别对应第 3、4 节。引言交代了取舍:分类也可以按 who / what / when / how to imitate,本文选择 "according to the computational formulations and techniques required to implement an LfD system"。

第 3 节的判据是两个映射是否为恒等。embodiment mapping(记录数据 → 学习者)决定是 Demonstration 还是 Imitation;record mapping(示教执行 → 记录数据)再把每类一分为二,得到 teleoperation、shadowing、sensors on teacher、external observation。每类都写成形式条件,如 teleoperation 是 gR(z, a) ≡ I(z, a)。选这个判据的理由写在正文:"the more mappings, the more difficult it is to recognize and reproduce the teacher's behavior",同时映射越多,对示教者的约束越少。

第 4 节的判据是「学到什么」:状态到动作的函数、世界动力学和奖励、动作的前置与后置条件。下一层按各分支自己的问题切:mapping function 按输出离散或连续分成 classification 和 regression,system model 按奖励来源分成 engineered 和 learned,plans 不再细分。

## 章节写法

- 分类出现处先用项目符号列出各类的定义、形式条件和节号(2.3.1、3.1、3.2、3.3),再逐小节展开。
- 小节内部:定义一段 → 优缺点一段(如 teleoperation 最直接,但要求机器人容易操控,高自由度人形难以遥操作)→ 按任务类型列代表工作,写成「做了什么任务 [引用]」,很少给数字。
- 4.1.2 regression 不按算法罗列,而是按「函数逼近发生在运行时还是运行前」排成连续谱:lazy learning、运行前先转成稀疏表示、运行前完成全部逼近。每个位置末尾写出代价:要保存全部数据、运行前额外计算、运行前计算最重。
- 后文复用前文的分类轴:5.1.1 讨论未示教状态时,按第 4 节的三种推导方法分别说明。
- 一个贯穿例子(把箱子从桌子搬到椅子,分拿起、移动、放下三步)在第 2、3 节反复出现:同一任务分别写成离散和连续状态,写成 mapping function、system model、plans 三种形式,再用来解释两个映射。

## 图表的用法

共 6 张图,没有表格。

- Figure 1:上半部分是策略推导(示教 → D → 策略推导 → π),下半部分是单步执行闭环(world → z → π → a),把 1.2 的形式化定义画出来。
- Figure 2:三种推导方法用同一套方框语法画成 (a)(b)(c) 三行,差别只在中间学到的量(f()、T 与 R、前后置条件 L 与 T)。
- Figure 3:一条链「Teacher Execution → Record Mapping → Recorded Execution → Embodiment Mapping → Learner」,定义两个映射。
- Figure 4:2 × 2 网格,列是 embodiment mapping 是否为恒等,行是 record mapping 是否为恒等,四个象限填入四类数据来源。
- Figure 5、6:两棵分类树。节点写类别名和节号,两层之间的框里写划分问题,如 "Manner of execution?"、"How is it recorded?"、"What is learned?"、"Reward function source?"。

## 引言与定位

动机从三面写:非专家也想定义机器人行为,但策略开发限于专家;基于模型的控制依赖模型精度;RL 的奖励难定义,真机逐状态探索代价高。贡献写得直接:"to our knowledge there exists no established structure for concretely placing work within the larger community"。1.3 单独处理术语,列出 11 个近义叫法(LbD、PbD、behavioral cloning、imitation 等),并声明不要求别人采用这套术语,只求全文一致。与其他综述的对比是一段文字,点名 2 篇:一本跨学科的书,一章 Handbook of Robotics;说明本文重在分类结构和实现细节,并把历史回顾交给后者。引言第一部分末尾给出章节路线。

## 结尾与展望

第 6 节 6 个方向:learned state features、temporal data、execution failures、new techniques for learning from experience、multi-robot、evaluation metrics。每条写法相同:当前做法 → 为什么不够 → 少数已有尝试 → "open area for future work"。6.6 指出缺少统一评测指标和直接比较,原因是多数方法只在单一领域和平台上测试。

结论三段:复述 LfD 的吸引力;复述分类结构(两个阶段、每个阶段的判据);按第 6 节顺序把 6 个方向压成一段。

## 可以借鉴到我们综述的地方

- **边上写问题的分类树**(支持计划中的 taxonomy 树):§2 的树第一层边写 "Which pathway executes the action?",分出 RUA / VLA / WAM;第二层边写 "What is predicted?"。每个节点标 §号,让图兼作目录。§4 训练方式和 §6 运行时模式可以各画一棵同样语法的树。
- **两个二元判据画成 2 × 2 网格**(支持计划中的形式化定义):把 §2 的分类规则画成 Figure 4 式网格,象限里填代表系统,空象限保留并说明原因;每个类别写成一个形式条件。
- **同一语法画多种方案**(支持「一个任务多种动作形式」图):仿 Figure 2,用同一套「观测 → 模型 → 动作 → 执行」方框,把同一任务画成文本位姿、工具调用、代码、动作 token 几行,只让中间一格不同。配一个搬箱子式的贯穿例子,在 §2–§3 反复使用。
- **按计算发生的时间排连续谱**(新增):§5、§6 的提速方法可仿 4.1.2,按「计算发生在部署前还是运行时」排序,每个位置写一句代价,直接为 §7 的 trade-off 铺垫。
- **术语段**(支持计划中的 glossary):在 §1 或 §2 列出语料里对 RUA 的近义叫法,声明本文用法只求一致。
- **后文复用分类轴**(新增):§7、§8、§9 按 §2 的类别或 §4 / §5 的小节逐一讨论,让各章用同一套坐标。

## 不建议照搬的

- 没有表格,几乎不报告数字;我们的结论依赖对比数据,不能只写「做了什么任务 [引用]」。
- 没有文献收集方法和语料统计,「recently published literature」的范围不明;我们已计划补这部分。
- 第 6 节 6 个方向平铺,不分组,也不给可做的实验;我们的 §9 已计划分组并为每个问题配实验,保持现有做法。
