# AI-Driven Development Agents (`ai-driven-dev-agents`)

AI駆動開発（AIDD: AI-Driven Development）を実用レベルで自律稼働させるための、工程別専門エージェントチームの仕様・テンプレート集です。

`AGENTS.md` を汎用エントリポイントとして採用しており、Google Antigravity・Cursor・Claude Code・Codex・GitHub Copilot などのAIエージェント環境で共通して利用できます。

---

## チーム概要

```mermaid
flowchart LR
    User([開発者 / PO]) <--> Orchestrator[<b>Lead Orchestrator</b><br/>全体統括・規模トリアージ]
    Orchestrator --> Spec[<b>Spec Designer</b><br/>仕様・受入基準 Gherkin]
    Spec --> Dev[<b>TDD Developer</b><br/>Red-Green-Refactor 実装]
    Dev <--> Critic[<b>Code Critic</b><br/>セキュリティ・エッジケース監査]
    Critic --> QA[<b>QA & E2E Verifier</b><br/>統合ビルド・E2Eテスト]
    QA --> Orchestrator
```

| エージェント | 役割 | 主な責務・アプローチ |
| :--- | :--- | :--- |
| [**Lead Orchestrator**](.agent/agents/lead-orchestrator.md) | 進行統括 | タスク規模トリアージ（S/M/L）、パイプライン制御、差し戻し上限管理 |
| [**Spec & Contract Designer**](.agent/agents/spec-designer.md) | 要件・仕様策定 | PRD作成（`docs/specs/`）、データ型・API仕様、受入基準（Given-When-Then） |
| [**TDD Developer**](.agent/agents/tdd-developer.md) | 実装・自己検証 | テスト駆動開発（Red-Green-Refactor）、最大5回の自己修復ループ |
| [**Adversarial Code Critic**](.agent/agents/code-critic.md) | 批判的レビュー | OWASP Top 10セキュリティ監査、仕様整合性、プロンプトインジェクション防御 |
| [**QA & E2E Verifier**](.agent/agents/qa-e2e-verifier.md) | 統合・E2E検証 | クリーンビルド、結合・E2Eテスト実行、未検証項目の明示レポート |

---

## 使い方ガイド (Usage Guide)

### 🔰 初心者向け：おまかせフルオート開発（Quick Start）

プログラミングの詳細な知識がなくても、**対象プロジェクトに `AGENTS.md` と `.agent/` をコピーして、統括エージェント（`lead-orchestrator`）に要望を伝えるだけ**で、仕様策定から実装・レビュー・テストまでが自動で進行します。

#### ステップ 0: 対象プロジェクトに `AGENTS.md` と `.agent/` をコピーする
開発したいプロジェクト（新規または既存リポジトリ）のルートディレクトリにコピーします。

```bash
# 1. 本リポジトリをクローン（初回のみ）
git clone https://github.com/adanas/ai-driven-dev-agents.git

# 2. 開発したいプロジェクト直下に AGENTS.md と .agent/ をコピー
cp ai-driven-dev-agents/AGENTS.md /path/to/your-project/
cp -r ai-driven-dev-agents/.agent /path/to/your-project/

# （任意）GitHub Actions の自動コードレビューCIも使う場合は .github/ もコピー
cp -r ai-driven-dev-agents/.github /path/to/your-project/

# 3. コピー先のプロジェクトフォルダを開いて作業を開始
cd /path/to/your-project/
```
※ AIツール（Antigravity / Cursor / Claude Code 等）はルート直下の `AGENTS.md` を自動読み込みし、`.agent/` 配下のエージェント定義・チェックリストを認識します。

#### ステップ 1: チャットで要望を伝える
AIアシスタントに作りたい機能や修正したい内容を伝えます。

> **プロンプト例:**
> ```text
> ユーザー登録・ログイン機能を作りたいです。
> ・メールアドレスとパスワードによる認証
> ・パスワードは安全にハッシュ化してDB保存
> ・JWTアクセストークンを発行
> lead-orchestrator を使って開発を進めてください。
> ```

#### ステップ 2: 仕様・作業計画を確認して承認する（Human-in-the-Loop）
`spec-designer` が要件定義書（`docs/specs/<YYYYMMDD>-<feature>.md`）、受入基準（Given-When-Then）、およびタスク作業計画を作成して提示します。
この際、オーケストレーターが**「この作業計画をGitHub Issueに登録しますか？（他の管理ツールをご利用の場合等はスキップ可能）」**と確認します。
- GitHub Issueに登録したい場合は「登録して進めて」
- Issue登録が不要（GitLab/Jiraやローカル等）な場合は「スキップして進めて」と返答します。

#### ステップ 3: あとは待つだけで完了
承認後は、自律的に裏側で作業が完結します：
1. `tdd-developer` がテストコードを書き、最小実装を行い、**全テスト合格まで自己修正ループ（最大5回）**を回します。
2. `code-critic` が**セキュリティ脆弱性や仕様整合性を厳しく審査**します（`Must Fix` があれば自動差し戻し・最大3回）。
3. `qa-e2e-verifier` が**全体のクリーンビルドと統合テスト**を実行し、未実行項目があれば理由を明記したレポートを作成します。

---

### 🚀 応用編：プロフェッショナル向け高度な活用術（Advanced Usage）

#### 1. タスク規模トリアージ（軽量ルート / Fast Track）
タイポ修正や数行のバグ修正など小規模なタスク（サイズS）では、仕様書策定とE2E検証を省略し、`tdd-developer` → `code-critic` の2ステップで高速に完結します。

#### 2. 単体エージェントのピンポイント活用（スポット起用）
フルパイプラインを走らせる必要がない場面では、特定のエージェントのみを単体で呼び出せます。

* **仕様策定・API設計のみを依頼したい時:**
  > 「`spec-designer` を使って、この要件に対するOpenAPIスキーマと、受入基準（Gherkin形式）を作成して。」
* **既存コードのセキュリティ診断・レビューのみを依頼したい時:**
  > 「`code-critic` を使って、最新のコミット差分のセキュリティ脆弱性（OWASP Top 10）や潜在的なバグを徹底レビューして。」
* **リファクタリングを安全に行いたい時:**
  > 「`tdd-developer` を使って、既存のテストがすべてPassすることを保証しながら、この関数の処理速度を改善して。」

#### 3. プロジェクト固有ルール・チェックリストの拡張
各エージェントは実行前にチェックリストやテンプレートを必ず読み込む設計になっています。プロジェクト固有のルールを追記するだけで全エージェントの振る舞いに反映されます。

* **[critic_code_review_checklist.md](.agent/checklists/critic_code_review_checklist.md)**:
  * プロジェクト固有の禁止API（例: Reactでの `dangerouslySetInnerHTML` 利用禁止）
  * 必須ミドルウェアや認可チェックのルールを追加
* **[template_prd_and_spec.md](.agent/specs/template_prd_and_spec.md)**:
  * チーム指定のドキュメントフォーマットや設計思想（DDD、クリーンアーキテクチャ等）を追加

#### 4. GitHub Actions CI連携（PR自動コードレビューBot）
本リポジトリには、Pull Requestが開かれた際に自動で `code-critic` によるセキュリティ・コードレビューを実行するGitHub Actionsワークフローが同梱されています。

1. **GitHubリポジトリのSecretsを設定**:
   - `Settings` → `Secrets and variables` → `Actions` → `Secrets` に移動
   - `GEMINI_API_KEY`（または `OPENAI_API_KEY`）を登録
   - （任意）`Variables` に `GEMINI_MODEL`（デフォルト: `gemini-2.5-flash`）を設定可能
2. **自動レビューの動作**:
   - PRが作成または更新されると、`.github/workflows/aidd-critic.yml` が自動トリガー
   - ロックファイル等の自動生成物を除外したGit差分と、PRタイトル/本文・関連仕様書（`docs/specs/`）を合わせて監査
   - 結果がPRのコメントに自動投稿・上書き更新されます
   - **判定が `REQUEST_CHANGES` の場合、マージがブロック（CI失敗）** され、品質が担保されます

#### 5. CIスクリプトのローカル単体テスト
```bash
python3 -m unittest discover -s tests -v
```

---

## ディレクトリ構成

```text
ai-driven-dev-agents/
├── AGENTS.md                             # 各AIツール共通の汎用エントリポイント
├── .github/
│   ├── workflows/
│   │   └── aidd-critic.yml               # PR自動コードレビューCI
│   ├── scripts/
│   │   └── run_critic_review.py          # レビュー実行スクリプト（外部依存なし）
│   └── pull_request_template.md          # AIDD標準PRテンプレート
├── .agent/
│   ├── agents/                           # 各専門エージェントの定義・プロンプト
│   │   ├── lead-orchestrator.md          # 統括・オーケストレーター
│   │   ├── spec-designer.md              # 仕様策定・受入基準設計
│   │   ├── tdd-developer.md              # TDD実装・自己検証
│   │   ├── code-critic.md                # 批判的コードレビュー・セキュリティ
│   │   └── qa-e2e-verifier.md            # 統合検証・E2E
│   ├── specs/                            # 仕様書・設計テンプレート
│   │   └── template_prd_and_spec.md      # Gherkin受入基準付きPRDテンプレート
│   ├── checklists/                       # 各種品質チェックリスト
│   │   ├── critic_code_review_checklist.md  # レビュー・セキュリティチェックリスト
│   │   └── qa_e2e_checklist.md          # 統合QA・E2Eチェックリスト
│   └── README.md                         # エージェント運用ガイド
├── tests/
│   └── test_run_critic_review.py         # CIレビュースクリプトの単体テスト
├── .gitignore
├── LICENSE
└── README.md                             # 本ドキュメント
```

---

## 特徴とコア設計思想

1. **仕様書駆動（Spec-Driven）**
   * 実装エージェントに直接コードを書かせるのではなく、まず `spec-designer` が受入基準（Given-When-Then）を明確化し `docs/specs/` に保存。後続のハルシネーションや認識ズレを未然に防ぎます。
2. **生成と評価の分離（Generative vs Adversarial）**
   * 実装者とは別の批判的ペルソナを持つ `code-critic` を独立させ、自己正当化バイアスを排除した厳格なコードレビューを実施します。
3. **自律的TDDループとサーキットブレーカー**
   * `tdd-developer` は全テスト合格まで自己修復ループを回しつつ、各工程に上限回数（TDD最大5回・Critic差し戻し最大3回・QA最大2回）を設けることで無限ループを防止します。
4. **最小限の人間介入（Human-in-the-Loop）**
   * 人間は「仕様確定時」と「PRマージ前」の2箇所だけレビューすれば良いため、開発スピードとガバナンスを両立できます。

---

## ライセンス

[MIT License](LICENSE)
