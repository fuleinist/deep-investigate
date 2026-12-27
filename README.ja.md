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

## できること

通常のリサーチプロンプトは、検索、記憶、理論を一度の処理で混ぜてしまいます。このスキルはそれらを分けます。5 つのステージを実行し、各ステージに必須の出口ゲートを設けます。すべての主張には評価が付き、すべての仮説には不整合スコアが付き、帰納されたすべての法則には 3 つの反証条件が付きます。

このスキルは、プレーンな Markdown と 4 つの決定的な Python スクリプトとして提供されます。スクリプトに必要なのは標準ライブラリだけで、ネットワーク呼び出しは一切行いません。

## なぜ必要なのか

自由形式の調査には、既知の失敗パターンが 3 つあります。

1. **検索結果と理論が混ざります。** エージェントは検索結果を要約し、その後で自分の推論を証拠として扱ってしまいます。ドシエの形式は、この 2 つを強制的に分けます。
2. **ノイズの下で論理帰納が崩れます。** 論理理論の帰納に関する 2025 年のベンチマークでは、タスクのノイズが 0.1 から 0.3 に上がると、GPT-4o の F1 は 0.75 から 0.22 に低下しました。ほかの 2 つのモデルは 0.00 まで落ち、根拠のない述語を生成しました。そのため、このスキルは帰納されたすべてのルールを記号的なステップで検証します。
3. **確証バイアスはスコアリングの中に隠れます。** 5 つの仮説すべてに当てはまる手がかりは、どの仮説も区別できません。このスキルは仮説を不整合の度合いで順位付けし、支持する証拠では決して順位付けしません。

## インストール

ディレクトリを、使っているエージェントハーネスのスキルルートにコピーしてください。ディレクトリ名は変えないでください。

```bash
git clone https://github.com/fuleinist/deep-investigate.git
cp -r deep-investigate ~/.config/agent-skills/deep-investigate
```

既知のルート：

- **Hermes Agent**：`~/.config/hermes/skills/` またはプロファイルの `skills/` ディレクトリ
- **OpenClaw**：`~/.openclaw/skills/`
- **Claude Code**：`~/.claude/skills/`
- **Cross-agent**：`~/.agents/skills/`

ほとんどのハーネスは `SKILL.md` の frontmatter を読み込み、トリガー時に本文をロードします。フォルダ名は `name` フィールドと一致している必要があります。

インストールを信頼する前に、テストしてください：

```bash
for f in scripts/*.py; do python "$f" --self-test; done
```

各スクリプトは 1 行を出力し、アサーションが失敗すると 0 以外のコードで終了します。

## クイックスタート

このスキルは、モデルのための手順書です。スクリプトはその中の決定的な部分です。スクリプトは単独でも実行できます。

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

次のような指示で、モデルに 5 つのステージを実行させます：

```text
Use the deep-investigate skill at the Forensic depth profile.
Question: why did metric X move in 2026?
Stop at exit gate 1 for my sign-off on the scope charter and the assumptions register.
```

## 5 つのステージ

| ステージ | レンズ | やること | 出口ゲート |
|---|---|---|---|
| 1. Scope（スコープ定義） | Supervisor（監督者） | 中心となる問い、対立する仮説、前提の登録簿を書きます | スコープ憲章が承認され、影響の大きい前提がすべて検証済みです |
| 2. Acquire（収集） | Detective（探偵） | 各主張を評価し、バイテンポラル台帳に書き込み、区間代数を監査し、不在クエリを 1 回実行します | 未解決の矛盾がなく、検証済みの不在が 1 件あります |
| 3. Induce（帰納） | Philosopher（哲学者） | 因果 DAG を起草し、法則を帰納し、法則ごとに 3 つの反証条件を出し、プレモーテムを行います | 3 つの反証条件が通過し、懸念スコアが 0.75 未満です |
| 4. Project（予測） | Psychohistorian（心理歴史学者） | 構造的圧力を採点し、類似事例をマッピングし、シナリオを枝刈りし、基準率を判断の起点にします | クラスタ間の矛盾がなく、各確率に基準率があります |
| 5. Publish（公開） | Supervisor（監督者） | ドシエを出力し、系譜をエクスポートし、ウォッチリストを添付します | すべての主張に出典があり、Brier ログが開始されています |

ステージ 1 には必ず `H_null`（効果なし）と `H_deception`（作り話）を含めます。どちらかが欠けたマトリクスは不完全です。

## 深度プロファイル

検索を始める前にプロファイルを選び、ユーザーに確認してください。

| プロファイル | クエリ数 | トークン | コスト | ガードレール |
|---|---|---|---|---|
| Triage | 25–40 | ~120k in / 25k out | $0.40–0.90 | 1 回の前提監査、基本的な評価、タイムライン監査、3 つの仮説 |
| Forensic | ~80 | ~250k in / 60k out | $1–3 | 完全な台帳、区間ソルバー、来歴タグ、因果 DAG、反証条件、プレモーテム |
| Cliodynamic | ~160 | ~900k in / 80k out | $3–7 | 多分岐の再帰、オントロジー帰納、構造モデル、シナリオの枝刈り |

コストの数値は、このスキルが実装している設計レポートに基づいています。見積もりではなく、計画用の目安として扱ってください。

## 評価モデル

2 つの独立した軸を使い、常に `B2` のようにペアで書きます。

**情報源の信頼性**：`A` 完全に信頼できる、`B` 通常は信頼できる、`C` かなり信頼できる、`D` 通常は信頼できない、`E` 信頼できない、`F` 判断できない。

**情報の確度**：`1` 確認済み、`2` おそらく真、`3` 真の可能性がある、`4` 真かどうか疑わしい、`5` ありそうにない、`6` 判断できない。

この分離には意味があります。信頼できる媒体でも、裏付けのない噂を伝えることはあります。`B4` は、単一のスコアよりもはるかに多くを伝えます。

各主張には、来歴タグも 1 つ付きます：

- `pratyaksa`：署名付きのツール呼び出しがその値を返しました
- `sabda`：名前のある情報源がその主張を述べています
- `anumana`：エージェントが、根拠のある 2 つ以上の主張からその主張を導きました
- `abhava`：対象を絞ったクエリで、予期された記録が存在しないことを確認しました

詳しい評価基準は [references/detective_sats.md](references/detective_sats.md) を参照してください。

## 懸念アキュムレータ

スーパーバイザーは各ステップの後にリーキー積分器を更新します。そのため、前提が崩れると実行が止まります。

```text
c(t+1) = (1 - lambda) * c(t) + lambda * e(t)
```

| イベント | `e(t)` |
|---|---|
| 整合する手がかり | 0.10 |
| 異常 | 0.65 |
| 直接の反証 | 0.95 |

`lambda = 0.35` のときの状態：

- **0.45 未満 — NOMINAL**：現在のブランチを続けます
- **0.45 から 0.74 — CONCERN**：前提を再監査し、検索範囲を広げます
- **0.75 以上 — BREACH**：実行を止め、崩れた前提を報告します

```bash
python scripts/temporal_check.py --concern 0.10 0.65 0.10 0.95 --lambda 0.35
```

## スクリプト

| スクリプト | 目的 | 入力 | 出力 |
|---|---|---|---|
| `temporal_check.py` | パス整合性付きの Allen 区間代数と、懸念トレース | JSON のタイムラインと制約 | 整合か不整合か、および矛盾したペア |
| `ach_and_falsify.py` | ACH スコアリング、反証条件の監査、法則のカバレッジテスト | JSON のマトリクス、法則、またはルール | 順位表と終了コード |
| `bitemporal_graph.py` | 置き換え（supersede）に対応した SQLite 証拠台帳と、PROV-O エクスポート | CLI フラグ | 行、`lineage.jsonld` |
| `morphological_cca.py` | Zwicky ボックスの枝刈りと予測の調整 | JSON のボックスまたはクラスタ | 残ったシナリオ、正規化された確率 |

スクリプトの設計ルール：

- 決定的な出力で、標準ライブラリのみを使います
- ネットワークにアクセスしないため、ドシエをオフラインで再現できます
- すべてのスクリプトに `--self-test` があり、アサーションは公開された代数と既知の失敗例から取っています
- シェルで判定できる終了コードを返します

## 出力

モデルは [assets/dossier_template.md](assets/dossier_template.md) を出力します。完全なドシエには、次のセクションがあります：

1. 確信度の記述を含む結論の要約
2. 推論とは分けた直接観察（`pratyaksa`）
3. 外部の証言（`sabda`）
4. 診断的な不在（`abhava`）
5. 置き換えられた行も残したバイテンポラルなタイムライン
6. ACH マトリクスと、除外された仮説
7. 帰納された法則と反証条件を含む因果モデル
8. 基準率と構造的圧力を含むシナリオ
9. 将来の指標のウォッチリスト
10. 系譜、限界、既知のギャップ

## 実行例

公開デモのドシエは、金価格と、米国および世界の経済を扱っています。ブラウザで [examples/gold-price-report.html](examples/gold-price-report.html) を開いてください。インライン CSS とインライン SVG を使った 1 つのファイルで、ネットワークからは何も読み込みません。

![Report header](assets/screens/report-top.jpg)

この実行では、評価済みの証拠 16 件、5 つの仮説を含む ACH マトリクス、残った法則 2 つ、シナリオ 4 つが得られました。レポートには、2026 年 1 月 29 日の 5,405.00 USD から 2026 年 11 月 27 日の 3,634.50 USD への価格下落、つまり 32.8 パーセントの下落が記録されています。また、自らの反証条件を満たせなかった法則と、出典を確認できなかった 13 個の数値も記録されています。

| 懸念トレース | ACH マトリクス |
|---|---|
| ![Concern trace](assets/screens/report-concern.jpg) | ![ACH matrix](assets/screens/report-ach.jpg) |

![Scenarios](assets/screens/report-scenarios.jpg)

このデモを作成したのは別のエージェントハーネスであり、このリポジトリの作者ではありません。フォーマットのサンプルとして扱い、投資助言とは考えないでください。

## ブランドマーク

| マーク | ファイル | 用途 |
|---|---|---|
| 名探偵コナンの指差しポーズを決めるシャーロック・ホームズ | `assets/brand/logo-8bit.png` | ヘッダーのロゴ |
| 虫めがねを持つチビ探偵 | `assets/brand/mascot-krea2.png` | 予備のマスコット |

どちらも 512 x 512 の PNG ファイルで、背景は透明。ヘッダーのロゴは Agnes Image 2.5 Flash が生成し、マスコットは Krea 2 Turbo が生成した。

## リポジトリ構成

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

## 制限事項

- このスキルは情報源を取得しません。検索ツールと取得ツールはハーネスが提供し、モデルはそれらが返した内容を評価します。
- スクリプトが監査するのは構造と代数です。情報源が真実を語ったかどうかは判断できません。
- 区間ソルバーは定性的な関係を扱います。タイムスタンプは、信頼できる場合にだけ与えてください。
- コストとトークンの数値は、1 つの設計レポートに基づいています。ご自身の実行で計測してください。
- Cliodynamic モードは、最もテストが少ないプロファイルです。予測に使い、結果は後で採点してください。

## ロードマップ

- フェーズ 2：共有ブラックボードとしての Graphiti または SQLite のバイテンポラルバックエンド、HMAC ツールレシート、永続的なチェックポイント
- フェーズ 3：定量テーブルに対する PC と NOTEARS による因果探索、情報源の再生を伴うルール統合、Brier のライブ追跡

## 出典

この手法は、Heuer の ACH と Key Assumptions Audit、NATO STANAG 2511 の二重評価、ニヤーヤ学派（Nyaya）の pramana に基づく来歴タグ、Pearl の因果グラフ、Popper の反証主義、Turchin の構造人口動態理論、Meadows のシステム原型、Gentner の構造写像、Zwicky の形態分析、Tetlock の超予測に基づいています。

## ライセンス

Apache 2.0。[LICENSE](LICENSE) を参照してください。
