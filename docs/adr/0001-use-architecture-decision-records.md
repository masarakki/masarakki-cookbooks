# 0001. ADRをリポジトリで管理する

- Status: Accepted
- Date: 2026-12-09

## Context

このリポジトリでは、構成や運用に関する決定がコードやPRの履歴に分散しやすい。
後から背景を確認できるよう、決定と理由をリポジトリ内に残す必要がある。

## Decision

Architecture Decision Record (ADR) を `docs/adr/` にMarkdownで管理する。

- ファイル名は `NNNN-title.md` とする。
- `docs/adr/0000-template.md` をテンプレートとして使う。
- 1つのADRで1つの決定を記録し、状態は `Proposed` / `Accepted` / `Superseded` / `Deprecated` で管理する。

## Consequences

- 決定の背景と影響をPRでレビュー・追跡できる。
- 軽量なMarkdownのため、特別なツールなしで運用できる。
- 決定が増えるにつれて連番と更新（Supersededなど）の運用が必要になる。
