# 0003. ユーザータスクは専用ユーザーとXDG/ZDOTDIR環境で実行する

- Status: Accepted
- Date: 2026-12-09

## Context

`client` / `developer` などのRoleには、ユーザーのホーム配下に設定やツールを配置するタスクがある。
実行ユーザーや環境変数が揃っていないと、rootのホームに配置されたり、設定ディレクトリが分散したりする。

## Decision

- ユーザー固有のタスクはPlaybookの `users` を `loop_var: user` でループして実行する。
- ユーザーごとのタスクブロックでは `become_user: "{{ user.name }}"` を設定する。
- 同じブロックで `ZDOTDIR` と `XDG_CONFIG_HOME` / `XDG_DATA_HOME` / `XDG_STATE_HOME` / `XDG_CACHE_HOME` を含む `environment` を設定する。
- タスク内の `$HOME` / `$ZDOTDIR` / `$XDG_*` などのパスは、Jinja式に展開せずリモートシェル変数としてそのまま記述する。

## Consequences

- ユーザー設定が期待する所有者・配置先に作成される。
- XDGベースのディレクトリ構成をタスク間で一貫して扱える。
- ユーザー向けタスクを追加する際は、既存の実行コンテキスト（`become_user` と `environment`）に従う必要がある。
