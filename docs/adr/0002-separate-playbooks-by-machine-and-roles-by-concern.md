# 0002. Playbookはマシン種別、Roleは関心事で分離する

- Status: Accepted
- Date: 2026-12-09

## Context

このリポジトリは複数のマシン種別（laptop / desktop / storage）をAnsibleで管理している。
設定の置き場所が曖昧だと、重複や肥大化したRoleが発生し、どのマシンに何が適用されるか追いにくくなる。

## Decision

- ルートのPlaybookはマシン種別を表す（`laptop.yml` / `desktop.yml` / `storage.yml`）。
- トップレベルのRoleは関心事を表す（`commons` / `client` / `developer` / `desktop` / `laptop` / `storage` など）。
- 設定は、それを必要とする最も狭い責務のRoleに置く。
- 全マシン共通は `commons`、desktop/laptop共通のユーザー環境は `client`、開発環境は `developer`、機種固有は `desktop` / `laptop` / `storage` に置く。
- 既存Roleに当てはまらない場合は独立した関心事のRoleを追加する。何でも集める `host` Roleは作らない。

## Consequences

- Playbookを見るとマシン種別ごとの適用範囲が分かり、Roleを見ると責務が分かる。
- 新しい設定を追加する際の配置判断が明確になる。
- 新しい関心事が増えたときはRole追加を検討する必要がある。
