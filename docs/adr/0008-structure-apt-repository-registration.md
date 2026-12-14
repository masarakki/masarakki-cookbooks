# 0008. aptリポジトリ登録とパッケージ導入を分離して構成する

- Status: Accepted
- Date: 2026-12-14

## Context

ベンダー提供パッケージを導入する際、aptリポジトリと署名鍵の登録、aptキャッシュ更新、パッケージ導入を同じ場所に場当たり的に書くと、Roleごとに構成がばらつく。
また `ansible.builtin.deb822_repository` はリポジトリ定義を配置するだけでaptキャッシュを更新しないため、同じ実行で直後に `apt` するとパッケージが見つからないことがある。

ADR 0002 はRoleを関心事で分離する方針を定め、ADR 0006 はベンダーパッケージ導入元の優先順位と鍵管理の方針を定めている。
本ADRは、それらに加えてRole内のタスク構成を揃える。

## Decision

- サードパーティaptリポジトリの署名鍵とリポジトリ定義は `tasks/repos/<name>.yml`（commonsのようにsystem配下に置くRoleでは対応する `repos/` 配下）に置く。
- 各Roleは `repos.yml` から個別のリポジトリタスクを `include_tasks` / `import_tasks` で読み込む。
- パッケージ導入は `packages.yml`（またはそのRoleのパッケージタスク）にまとめ、`repos.yml` の後に実行する。
- 可能な限り `apt` の `name` に複数パッケージを指定し、導入は1タスクでまとめる。
- 同じ実行で登録したリポジトリのパッケージを導入する `apt` タスクでは `update_cache: true` を指定する。
- リポジトリ登録自体は ADR 0006 に従い、`get_url` で鍵を配置し（`force: true`）、`ansible.builtin.deb822_repository` で宣言的に管理する。
- リポジトリが不要になった場合も `repos/<name>.yml` を残し、`deb822_repository` / keyring / パッケージを `state: absent` などの削除状態として記述する。履歴と削除手順を同じ場所に残すため、ファイルを黙って消さない。

## Consequences

- リポジトリ登録とパッケージ導入の置き場所が揃い、既存Roleと同じパターンで追加できる。
- リポジトリ登録直後の `apt` 失敗を避けやすくなる。
- `update_cache: true` により不要なキャッシュ更新が増える場合があるが、導入の確実性と単純さを優先する。
- Dockerや自己更新する `.deb` のような既存の例外的構成は、触る機会にこの方針へ寄せる。
