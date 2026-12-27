<p align="center"><a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner.svg">
    <img src="assets/brand/banner.svg" alt="deep-investigate: evidence-graded investigations for AI agents" width="880">
  </picture>
</p>

<h1 align="center">deep-investigate</h1>

<p align="center">
  <img src="assets/brand/logo-8bit.png" alt="deep-investigate 8-bit logo: Sherlock Holmes striking Detective Conan's pointing pose" width="200">
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: Apache 2.0" src="https://img.shields.io/badge/license-Apache--2.0-C9A227.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-1B2A38.svg">
  <img alt="Agent Skills" src="https://img.shields.io/badge/format-agent%20skills-1B2A38.svg">
  <img alt="No network calls" src="https://img.shields.io/badge/scripts-no%20network%20calls-2F7D5B.svg">
</p>

<p align="center"><em>An Agent Skill that turns a research prompt into an auditable investigation dossier.</em></p>

---

## 它做什么

普通的研究提示词会在一次处理中混合检索、记忆和理论。这个技能把它们分开。它分五个阶段运行，每个阶段都有一道必须通过的退出关卡。每条论断都带一个评级，每个假设都带一个不一致性得分，每条归纳出的规律都带三个证伪条件。

本技能以纯 Markdown 文件加四个确定性 Python 脚本的形式发布。这些脚本只需要标准库，并且不发起任何网络调用。

## 为什么要做它

自由形式的调查有三种已知的失败方式。

1. **检索与理论混在一起。** 智能体先总结一条搜索结果，然后把自己的推断当作证据。档案格式强制把两者分开。
2. **逻辑归纳在噪声下崩溃。** 在 2025 年一项关于逻辑理论归纳的基准测试中，当任务噪声从 0.1 升到 0.3 时，GPT-4o 的 F1 从 0.75 降到 0.22。另外两个模型降到 0.00，并生成了没有依据的谓词。因此，本技能用一个符号步骤检验每条归纳出的规则。
3. **确认偏误藏在评分里。** 一条与五个假设都相符的线索，无法区分其中任何一个。本技能按不一致性给假设排序，从不按支持证据排序。

## 安装

把目录复制到你的智能体框架（harness）的技能根目录下。保留目录名。

```bash
git clone https://github.com/fuleinist/deep-investigate.git
cp -r deep-investigate ~/.config/agent-skills/deep-investigate
```

已知的根目录：

- **Hermes Agent**：`~/.config/hermes/skills/` 或 profile 中的 `skills/` 目录
- **OpenClaw**：`~/.openclaw/skills/`
- **Claude Code**：`~/.claude/skills/`
- **Cross-agent**：`~/.agents/skills/`

大多数框架会读取 `SKILL.md` 的 frontmatter，并在触发时加载正文。文件夹名必须与 `name` 字段一致。

在信任这次安装之前，先测试一下：

```bash
for f in scripts/*.py; do python "$f" --self-test; done
```

每个脚本输出一行，断言失败时以非零状态码退出。

## 快速开始

本技能是给模型的一套流程。脚本是其中确定性的部分。你可以单独运行它们。

```bash
# 1. Check a timeline for a contradiction
python scripts/temporal_check.py check examples/timeline_bad.json

# 2. Score an ACH matrix by inconsistency
python scripts/ach_and_falsify.py ach examples/ach.json

# 3. Audit three falsifiers per law
python scripts/ach_and_falsify.py falsify examples/laws.json

# 4. Keep a rule only above the coverage and confidence floor
python scripts/ach_and_falsify.py coverage examples/coverage.json

# 5. Prune a Zwicky box by pairwise consistency
python scripts/morphological_cca.py prune examples/box.json

# 6. Reconcile clustered forecasts by trace quality
python scripts/morphological_cca.py reconcile examples/forecasts.json

# 7. Write evidence to a bi-temporal ledger, then export PROV-O
python scripts/bitemporal_graph.py add --db graph.db --subj "Company A" --pred funds \
  --obj "Company B" --t-valid 2024-01-01 --admiralty B2 --pramana sabda --receipt h1
python scripts/bitemporal_graph.py export --db graph.db --out lineage.jsonld
```

用类似下面的说明让模型运行五个阶段：

```text
Use the deep-investigate skill at the Forensic depth profile.
Question: why did metric X move in 2026?
Stop at exit gate 1 for my sign-off on the scope charter and the assumptions register.
```

## 五个阶段

| 阶段 | 视角 | 你要做的 | 退出关卡 |
|---|---|---|---|
| 1. Scope（界定） | Supervisor（监督者） | 写出核心问题、对立假设和前提登记表 | 范围章程获批，没有未经审视的高影响前提 |
| 2. Acquire（采集） | Detective（侦探） | 为每条论断评级，写入双时态账本，审计区间代数，执行一次缺失查询 | 没有未解决的矛盾，有一项已验证的缺失 |
| 3. Induce（归纳） | Philosopher（哲学家） | 起草因果 DAG，归纳规律，为每条规律给出三个证伪条件，进行事前验尸 | 三个证伪条件通过，担忧得分低于 0.75 |
| 4. Project（推演） | Psychohistorian（心理史学家） | 为结构性压力打分，映射类比案例，剪枝情景，以基础比率为锚 | 没有跨簇冲突，每个概率都有基础比率 |
| 5. Publish（发布） | Supervisor（监督者） | 渲染档案，导出溯源链，附上观察清单 | 每个断言都有引用，Brier 日志已开始记录 |

阶段 1 始终包含 `H_null`（无效应）和 `H_deception`（掩护说法）。缺少其中任何一个的矩阵都不完整。

## 深度档位

在检索开始前选好档位，并与用户确认。

| 档位 | 查询数 | Token 数 | 成本 | 防护措施 |
|---|---|---|---|---|
| Triage | 25–40 | ~120k in / 25k out | $0.40–0.90 | 单轮前提审计，基础评级，时间线审计，3 个假设 |
| Forensic | ~80 | ~250k in / 60k out | $1–3 | 完整账本，区间求解器，溯源标签，因果 DAG，证伪条件，事前验尸 |
| Cliodynamic | ~160 | ~900k in / 80k out | $3–7 | 多分支递归，本体归纳，结构模型，情景剪枝 |

成本数据来自本技能所实现的那份设计报告。请把它们当作规划估算，而不是报价。

## 评级模型

两条相互独立的维度，总是成对书写，例如 `B2`。

**来源可靠性**：`A` 完全可靠，`B` 通常可靠，`C` 比较可靠，`D` 通常不可靠，`E` 不可靠，`F` 无法判断。

**信息可信度**：`1` 已证实，`2` 很可能为真，`3` 可能为真，`4` 真实性存疑，`5` 不太可能，`6` 无法判断。

这种拆分很重要。一个可靠的媒体仍可能传播未经证实的传闻，而 `B4` 所传达的信息比任何单一分数都多。

每条论断还带一个溯源标签：

- `pratyaksa`：一次签名的工具调用返回了该值
- `sabda`：一个具名来源陈述了该论断
- `anumana`：智能体从两条或更多有依据的论断推导出该论断
- `abhava`：一次定向查询确认预期的记录不存在

完整的评分细则见 [references/detective_sats.md](references/detective_sats.md)。

## 担忧累积器

监督者在每一步之后更新一个泄漏积分器，因此一旦某个前提被打破，运行就会停止。

```text
c(t+1) = (1 - lambda) * c(t) + lambda * e(t)
```

| 事件 | `e(t)` |
|---|---|
| 一致的线索 | 0.10 |
| 异常 | 0.65 |
| 直接反驳 | 0.95 |

`lambda = 0.35` 时的状态：

- **低于 0.45 — NOMINAL**：继续当前分支
- **0.45 到 0.74 — CONCERN**：重新审计前提，扩大搜索范围
- **0.75 及以上 — BREACH**：停止运行，报告被打破的前提

```bash
python scripts/temporal_check.py --concern 0.10 0.65 0.10 0.95 --lambda 0.35
```

## 脚本

| 脚本 | 用途 | 输入 | 输出 |
|---|---|---|---|
| `temporal_check.py` | 带路径一致性的 Allen 区间代数，外加担忧轨迹 | JSON 时间线和约束 | 一致或不一致，并列出相互矛盾的对 |
| `ach_and_falsify.py` | ACH 评分、证伪条件审计、规律覆盖度测试 | JSON 矩阵、规律或规则 | 排名表和退出码 |
| `bitemporal_graph.py` | 支持替代（supersede）的 SQLite 证据账本，外加 PROV-O 导出 | CLI 参数 | 数据行，`lineage.jsonld` |
| `morphological_cca.py` | Zwicky 盒剪枝和预测协调 | JSON 盒或簇 | 留存的情景，归一化后的概率 |

脚本的设计规则：

- 输出确定，只用标准库
- 不访问网络，因此档案可以离线重放
- 每个脚本都有 `--self-test`，断言取自已发表的代数和已知的失败案例
- 退出码可由 shell 检测

## 输出

模型渲染 [assets/dossier_template.md](assets/dossier_template.md)。一份完整的档案包含以下部分：

1. 执行结论，附置信度说明
2. 直接观察（`pratyaksa`），与推断分开
3. 外部证言（`sabda`）
4. 诊断性缺失（`abhava`）
5. 双时态时间线，保留被替代的行
6. ACH 矩阵和被排除的假设
7. 因果模型，含归纳出的规律和证伪条件
8. 情景，含基础比率和结构性压力
9. 未来指标观察清单
10. 溯源链、局限和已知缺口

## 示例运行

一份公开的演示档案涵盖金价以及美国和全球经济。在浏览器中打开 [examples/gold-price-report.html](examples/gold-price-report.html)。它是单个文件，使用内联 CSS 和内联 SVG，不从网络加载任何内容。

![Report header](assets/screens/report-top.jpg)

这次运行产出了 16 条已评级的证据、一个包含五个假设的 ACH 矩阵、两条留存的规律和四个情景。报告记录了金价从 2026 年 1 月 29 日的 5,405.00 USD 跌到 2026 年 11 月 27 日的 3,634.50 USD，跌幅为 32.8%。它还记录了那条未通过自身证伪条件的规律，以及它无法找到来源的 13 个数字。

| 担忧轨迹 | ACH 矩阵 |
|---|---|
| ![Concern trace](assets/screens/report-concern.jpg) | ![ACH matrix](assets/screens/report-ach.jpg) |

![Scenarios](assets/screens/report-scenarios.jpg)

这份演示由另一个智能体框架生成，而不是本仓库的作者。请把它当作格式样例，而不是投资建议。

## 品牌标识

| 标识 | 文件 | 用途 |
|---|---|---|
| 摆出《名侦探柯南》指认姿势的福尔摩斯 | `assets/brand/logo-8bit.png` | 页首 Logo |
| 拿放大镜的 Q 版小侦探 | `assets/brand/mascot-krea2.png` | 备用吉祥物 |

两个标识都是 512 x 512 的 PNG 文件，背景透明。页首 Logo 由 Agnes Image 2.5 Flash 生成，吉祥物由 Krea 2 Turbo 生成。

## 仓库结构

```text
deep-investigate/
├── SKILL.md                      entry point, five stages, exit gates
├── references/
│   ├── detective_sats.md         grading, provenance tags, ACH rules
│   ├── philosopher_methods.md    abduction, causal DAG audit, falsifiers
│   └── psychohistorian_models.md structural pressures, analogues, base rates
├── scripts/                      four deterministic tools
├── assets/
│   ├── dossier_template.md       output skeleton
│   ├── brand/                    logo and banner, light and dark
│   └── screens/                  screenshots of the demo dossier
├── examples/                     sample inputs and one full report
└── LICENSE
```

## 局限

- 本技能不抓取来源。搜索和抓取工具由框架提供，模型负责为它们返回的内容评级。
- 脚本审计的是结构和代数。它们无法告诉你某个来源是否说了真话。
- 区间求解器处理的是定性关系。只有在你信任时间戳时，才把它们交给它。
- 成本和 token 数据来自一份设计报告。请测量你自己的运行。
- Cliodynamic 模式是测试最少的档位。把它用于预测，并在事后为结果打分。

## 路线图

- 第 2 阶段：以 Graphiti 或 SQLite 双时态后端作为共享黑板，HMAC 工具回执，持久化检查点
- 第 3 阶段：在定量表格上进行 PC 和 NOTEARS 因果发现，带来源重放的规则整合，实时 Brier 追踪

## 出处

本方法借鉴了 Heuer 的 ACH 和 Key Assumptions Audit、NATO STANAG 2511 双重评级、正理派（Nyaya）的 pramana 溯源标签、Pearl 的因果图、Popper 的证伪主义、Turchin 的结构人口理论、Meadows 的系统基模、Gentner 的结构映射、Zwicky 的形态分析，以及 Tetlock 的超级预测。

## 许可证

Apache 2.0。见 [LICENSE](LICENSE)。
