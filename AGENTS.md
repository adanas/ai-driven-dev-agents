# AI-Driven Development (AIDD) Agents Guide

このリポジトリは **AI駆動開発（AIDD）** の工程別専門エージェントチーム（`.agent/` 配下）を採用しています。
AIアシスタント（Antigravity / Cursor / Claude Code / GitHub Copilot 等）は、開発タスクの依頼を受けた際、以下の規約とエージェント定義に従って作業を進めてください。

---

## 1. 専門エージェント一覧

| エージェント名 | 定義ファイル | 主な責務 |
| :--- | :--- | :--- |
| `lead-orchestrator` | `.agent/agents/lead-orchestrator.md` | 全体統括、タスク規模トリアージ、工程連携・差し戻し制御 |
| `spec-designer` | `.agent/agents/spec-designer.md` | 要件定義、データ/API設計、受入基準（Gherkin）、作業計画策定 |
| `tdd-developer` | `.agent/agents/tdd-developer.md` | TDD（Red-Green-Refactor）実装、ローカル自己検証 |
| `code-critic` | `.agent/agents/code-critic.md` | OWASPセキュリティ・エッジケース・設計品質の批判的レビュー |
| `qa-e2e-verifier` | `.agent/agents/qa-e2e-verifier.md` | 全体ビルド、結合・E2Eテスト、実動作確認レポート作成 |

---

## 2. タスク規模トリアージ（Fast Track / Full Pipeline）

すべての依頼にフル工程を強制せず、規模に応じてルートを選択します：

* **S（軽量ルート / Fast Track）**: タイポ修正、数行のバグ修正、軽微なリファクタリング、設定変更
  * フロー: `tdd-developer`（実装＋テスト） → `code-critic`（レビュー）
* **M / L（フルパイプライン）**: 新機能追加、API/DBスキーマ変更、複数モジュールに跨る改修、破壊的変更
  * フロー: `spec-designer`（仕様策定・承認） → `tdd-developer` → `code-critic` → `qa-e2e-verifier`

---

## 3. 共通規約・ガードレール

1. **参照すべきテンプレートとチェックリスト**:
   * 仕様策定時: `.agent/specs/template_prd_and_spec.md`
   * コードレビュー時: `.agent/checklists/critic_code_review_checklist.md`
   * QA/E2E検証時: `.agent/checklists/qa_e2e_checklist.md`
2. **仕様書の保存先規約**:
   * 新規策定した仕様書は `docs/specs/<YYYYMMDD>-<feature-slug>.md` に保存する（既存プロジェクトに別の仕様書ディレクトリ規約がある場合はそちらを優先）。
3. **ブランチ運用**:
   * `main` / `master` ブランチへの直接変更は避け、作業前にフィーチャーブランチ（例: `feat/...`, `fix/...`）を作成する。
4. **サーキットブレーカー（無限ループ防止）**:
   * TDDの自己修復ループは **最大5回**、`code-critic` からの差し戻しは **最大3回**、`qa-e2e-verifier` からの差し戻しは **最大2回** を上限とし、超過時は原因・試行履歴をまとめてユーザーへエスカレーションする。
5. **ハルシネーション・捏造の禁止**:
   * テストフレームワークやDB・ブラウザ環境などの制約により実行できなかった検証項目は、絶対に「成功」と偽らず **「未検証（SKIPPED）」と理由** を明記して報告する。
