# 0007. DockerはUbuntuのdocker.ioパッケージを使う

- Status: Accepted
- Date: 2026-12-14

## Context

DockerはDocker社のベンダーaptリポジトリ（`docker-ce`）とUbuntuのaptリポジトリ（`docker.io`）のどちらからでも導入できる。
ベンダーリポジトリは新しいバージョンを継続的に提供するが、Ubuntuのリリースアップグレード時にサードパーティのリポジトリが無効化され、鍵とリポジトリの再設定が必要になる。
実際に既存ホストではアップグレード後にベンダーリポジトリが無効化され、旧リリース向けの`docker-ce`が更新できない状態が残った。

ADR 0006では、できるだけ低コストで冪等性と更新有無を検査できる導入方法を優先し、Ubuntu標準のaptリポジトリを第一候補としている。

## Decision

- 全マシンでUbuntuの`docker.io`パッケージを使う。
- ComposeとbuildxはUbuntuの`docker-compose-v2`と`docker-buildx`を使う。
- Docker社のリポジトリ・鍵・`docker-ce`系パッケージは導入しない。
- DockerのバージョンはUbuntu 26.04が提供するものに従う。

## Consequences

- ベンダーリポジトリと鍵の管理が不要になり、Dockerの更新が`unattended-upgrades`の対象になる。
- Engine、Compose、buildxのバージョンはDocker社の最新版より遅れる。Ubuntuのサポート期間中はセキュリティ修正のみで、機能更新は基本的に入らない。
- 新しいDockerの機能が必要になった場合は、このADRを見直し、ベンダーリポジトリへの切り替えを検討する。
