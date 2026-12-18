# AI-Driven Development (AIDD) Agent Team

本ディレクトリは、自律的かつ高品質なソフトウェア開発を実現するための「AI駆動開発（AIDD）専門エージェント群」のプロンプト仕様、運用チェックリスト、ワークフロー定義を格納しています。
リポジトリルート直下の [`AGENTS.md`](../AGENTS.md) から自動的に参照されます。

---

## 1. チーム構成と責務

| エージェント名 | 責務・役割 | 主要入力 (Input) | 主要出力 (Output) | 主な権限 |
| :--- | :--- | :--- | :--- | :--- |
| **`lead-orchestrator`** | 規模トリアージ・パイプライン制御・差し戻し上限管理 | ユーザー要望、各工程の報告 | サブエージェントへの指示、最終納品物 | Subagent呼び出し, 実行 |
| **`spec-designer`** | 要件定義・API/型設計・受入基準（Given-When-Then）策定 | 曖昧なユーザー要望、既存コード | 厳密なPRD/仕様書（`docs/specs/`）、タスクWBS | コード読み取り, ドキュメント出力 |
| **`tdd-developer`** | テスト駆動開発（Red-Green-Refactor）、自己検証（上限5回） | 仕様書、受入基準、コードベース | 実装コード、単体テスト、実行結果ログ | コード編集, コマンド実行 |
| **`code-critic`** | 批判的レビュー、セキュリティ監査、仕様整合性チェック | 実装差分（Diff）、仕様書、PR本文 | 厳密な判定（`APPROVE` / `REQUEST_CHANGES`） | 読み取り専用（客観性担保） |
| **`qa-e2e-verifier`** | 全体ビルド、結合・E2Eテスト、リリース判定 | レビュー承認ブランチ、シナリオ | 検証レポート（`PASS` / `FAIL` / `SKIPPED`） | コマンド実行, テストコード編集 |

---

## 2. ワークフロー（Standard Operating Procedure）

* **サイズS（軽量ルート）**: Phase 2 (`tdd-developer`) → Phase 3 (`code-critic`) のみで高速完結。
* **サイズM/L（フルパイプライン）**: 以下の全フェーズを実行。

```mermaid
sequenceDiagram
    autonumber
    actor User as 開発者 / ユーザー
    participant Orchestrator as Lead Orchestrator
    participant Spec as Spec Designer
    participant Dev as TDD Developer
    participant Critic as Code Critic
    participant QA as QA & E2E Verifier

    User->>Orchestrator: 新機能・修正の要望
    Note over Orchestrator: ブランチ確認 & 規模トリアージ (S / M・L)
    Orchestrator->>Spec: 要求分析・仕様・作業計画策定を依頼
    Spec-->>Orchestrator: docs/specs/ に仕様書・受入基準・作業計画を作成
    Orchestrator->>User: 仕様と作業計画の提示 & GitHub Issue登録の要否確認
    opt GitHub Issue登録を希望する場合
        Orchestrator->>User: GitHub Issue作成完了報告
    end

    Orchestrator->>Dev: TDDサイクルで実装を依頼
    loop Red -> Green -> Refactor (最大5回)
        Dev->>Dev: テスト作成 → 実装 → ローカルテスト実行
    end
    Dev-->>Orchestrator: 実装完了 & テスト結果証跡

    Orchestrator->>Critic: 批判的コードレビュー・セキュリティ監査
    alt 指摘事項あり (REQUEST_CHANGES / 最大3回)
        Critic-->>Orchestrator: 差し戻し指示 & Must Fix 一覧
        Orchestrator->>Dev: 修正依頼
        Dev-->>Orchestrator: 修正 & 再テスト完了
    else 合格 (APPROVE)
        Critic-->>Orchestrator: レビュー承認
    end

    Orchestrator->>QA: 全体ビルド & E2E統合テスト依頼 (最大2回)
    QA->>QA: ビルド・依存関係・シナリオ検証
    QA-->>Orchestrator: 検証レポート (PASS / SKIPPED理由明記)
    Orchestrator->>User: 完了報告 & PR作成案内
```

---

## 3. 各エージェントのプロンプト詳細
- [Lead Orchestrator](agents/lead-orchestrator.md)
- [Spec & Contract Designer](agents/spec-designer.md)
- [TDD Developer](agents/tdd-developer.md)
- [Adversarial Code & Security Critic](agents/code-critic.md)
- [QA & E2E Verifier](agents/qa-e2e-verifier.md)

## 4. テンプレート・チェックリスト
- [仕様書・受入基準テンプレート](specs/template_prd_and_spec.md)
- [コードレビュー・セキュリティチェックリスト](checklists/critic_code_review_checklist.md)
- [統合QA・E2E検証チェックリスト](checklists/qa_e2e_checklist.md)

## 5. CI/CD連携（GitHub Actions）
- ワークフロー定義: [`.github/workflows/aidd-critic.yml`](../.github/workflows/aidd-critic.yml)
- レビュー実行エンジン: [`.github/scripts/run_critic_review.py`](../.github/scripts/run_critic_review.py)
- PRテンプレート: [`.github/pull_request_template.md`](../.github/pull_request_template.md)
- 単体テスト: [`tests/test_run_critic_review.py`](../tests/test_run_critic_review.py)
