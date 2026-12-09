# ADR

このディレクトリでは Architecture Decision Record (ADR) を管理します。

## ルール

- ファイル名は `NNNN-title.md`（4桁の連番 + kebab-case）にする。
- 1つのADRは1つの決定を記録する。
- ステータスは `Proposed` / `Accepted` / `Superseded` / `Deprecated` のいずれかとする。
- 決定を置き換えた場合は、古いADRのステータスを `Superseded` に更新し、新しいADRへのリンクを記載する。

## 一覧

- [0000-template.md](0000-template.md) - テンプレート
- [0001-use-architecture-decision-records.md](0001-use-architecture-decision-records.md) - ADRをリポジトリで管理する
