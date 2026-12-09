# 0004. 検証はVagrant provisionで行う

- Status: Accepted
- Date: 2026-12-09

## Context

このリポジトリはAnsible Playbook/Roleでマシン構成を管理しており、一般的なアプリケーションコード向けのlint/test/typecheck基盤は用意していない。
一方で、実際の適用結果は対象OS環境で確認する必要がある。

## Decision

- このリポジトリの検証手段はVagrantによるプロビジョニングとする。
- 全体は `vagrant provision`、対象を絞る場合は `vagrant provision laptop` / `vagrant provision desktop` / `vagrant provision storage` を使う。
- lint / test / formatter / typecheck / CI を前提とした手順は、このリポジトリの標準検証には含めない。

## Consequences

- 変更は実際のプロビジョニング手順に近い形で確認できる。
- 検証にはVagrant環境が必要で、実行コストは一般的な静的チェックより高い。
- 軽量な静的チェックを導入する場合は、別途ADRで決定する。
