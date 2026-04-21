<p align="center">
  <img src="assets/banner.svg" alt="bakcheck" width="820">
</p>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"></a>
  <img src="https://img.shields.io/badge/Tests-34%20passing-22C55E?style=for-the-badge" alt="Tests">
  <img src="https://img.shields.io/badge/License-MIT-3B82F6?style=for-the-badge" alt="License">
</p>

<p align="center">
  <a href="README.md">English</a> | <strong>日本語</strong>
</p>

**bakcheck** は、ソースディレクトリとバックアップディレクトリを比較してバックアップの整合性を検証するCLIツールです。欠落ファイル、サイズのずれ、追加ファイル、SHA256ハッシュの不一致を検出します。再コピーは不要です。

## 特徴

- ファイル数、合計サイズ、SHA256ハッシュでディレクトリを比較
- スポットチェックモード: N個のファイルをランダムにサンプリングしてハッシュ検証（高速）
- フルハッシュモード: 全ファイルを検証（完全、低速）
- CIフレンドリー: 終了コード 0 = 正常、1 = 問題あり
- JSON出力で自動化対応
- Python標準ライブラリのみ（外部依存なし）

## インストール

```bash
pip install bakcheck
```

## クイックスタート

```bash
# 基本比較（ファイル数 + サイズ）
bakcheck verify ./my-project/ ./backup/my-project/

# 50ファイルをSHA256でスポットチェック
bakcheck verify --spot-check 50 ./my-project/ ./backup/my-project/

# 全ファイルのハッシュ検証
bakcheck verify --full-hash ./my-project/ ./backup/my-project/

# CI用JSON出力
bakcheck verify --format json ./src/ ./backup/ > report.json

# ファイルにレポート保存
bakcheck verify --output report.txt ./src/ ./backup/
```

## 出力例

```
============================================================
  bakcheck -- Backup Integrity Report
============================================================

  Source: /home/user/my-project
  Backup: /mnt/backup/my-project

------------------------------------------------------------
  Source files:         142  (23.4 MB)
  Backup files:         140  (23.1 MB)
------------------------------------------------------------
  Spot-checked:          50  files (SHA256)

  FAIL -- 3 issue(s) found:

  Missing in backup (2):
    - docs/roadmap.md
    - src/utils.py

  Size drift (1):
    ~ data/config.json

============================================================
```

## CLIリファレンス

| コマンド | 説明 |
|---------|------|
| `bakcheck verify <src> <bak>` | ソースとバックアップを比較 |
| `bakcheck version` | バージョン表示 |

### verify オプション

| オプション | 説明 |
|--------|------|
| `--spot-check N` | NファイルをランダムにSHA256検証 |
| `--full-hash` | 全ファイルをハッシュ検証（低速） |
| `--format text\|json` | 出力形式（デフォルト: text） |
| `--output FILE` | レポートをファイルに保存 |

## ユースケース

- 夜間バックアップジョブの正常完了確認
- リストア前検証: バックアップが正常か確認
- CI/CD: バックアップのずれでパイプラインを失敗させる
- NAS/クラウド同期の検証
- マイグレーションの健全性チェック

## 開発

```bash
git clone https://github.com/izag8216/bakcheck.git
cd bakcheck
pip install -e ".[dev]"
pytest
```

## ライセンス

MIT
