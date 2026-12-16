# SharePoint Git History Starter Kit

GitHub 等のホスティングを使わず、SharePoint のドキュメントライブラリに `.git` を含む Git 正本を置き、Copilot Chat で Git 操作、SharePoint リストで履歴を検索、Copilot in SharePoint で既存の HTML ビューを更新する運用のための公開用テンプレートです。

**これは GitHub や Git サーバーの代替ではありません。** SharePoint が Git の atomic push/clone/merge を提供するわけではなく、Copilot の各機能が必ず利用できるわけでもありません。Git を実行できる環境で正本の完全なコピーを検証し、戻すときも破壊的な上書きを避けてください。

## 何が入っているか

- `docs/OPERATIONS.md`：最初の導入、通常更新、復旧、監査、トラブル時の手順（画面操作とコピペ単位）
- `docs/ARCHITECTURE.md`：データの権威と鮮度、制約、ロール分担、列の推奨構成
- `docs/PUBLISHING.md`：GitHub 公開前の匿名化・ライセンス・秘匿情報チェック
- `prompts/`：Copilot Chat と Copilot in SharePoint それぞれへの依頼文
- `scripts/git_history_export.py`：Git 正本から履歴 CSV/JSON を読み取り専用で生成
- `scripts/verify_history.py`：CSV を `.git` のコミット・親・作成者と照合
- `scripts/build_dashboard.py` / `dashboard/template.html`：固定スナップショットのローカル HTML を生成（既存ビューの改変なし）
- `examples/`：架空のデータで生成したデモ
- `skill-package.zip`：再利用可能なエージェント Skill のパッケージ（別途 Skill 管理画面で読み込み）

## まず動かす（Git と Python 3 が使える環境）

```bash
# 既存 Git リポジトリの完全なローカルコピーを用意する。ここでは例として /path/to/repo。
python3 scripts/git_history_export.py --repo /path/to/repo --out-dir /path/to/export
python3 scripts/verify_history.py --repo /path/to/repo --csv /path/to/export/history.csv
python3 scripts/build_dashboard.py --data /path/to/export/history.json --out /path/to/export/dashboard.html
```

Git を利用できない利用者は、`prompts/COPILOT_CHAT.md` の依頼文を Copilot Chat に貼り、**実際の正本を読めたか**を結果として確認します。仮のコミット、日時、タグを入力しないでください。生成したデータはリストとビューに**自動同期されません**。

## 公開に関する方針

公開物に実際の `.git`、顧客名、社内 URL、実メール、アクセストークン、環境固有の既存ビュー定義やスクリーンショットを入れません。`examples/` は架空のデータのみ。別テナントで動くこと、Copilot の権限や機能が揃うことは保証しません。

ライセンス：MIT（`LICENSE`）。社内 Git リポジトリの権利は移転しません。
