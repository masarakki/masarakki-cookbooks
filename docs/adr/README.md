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
- [0002-separate-playbooks-by-machine-and-roles-by-concern.md](0002-separate-playbooks-by-machine-and-roles-by-concern.md) - Playbookはマシン種別、Roleは関心事で分離する
- [0003-run-user-tasks-with-xdg-zdotdir-environment.md](0003-run-user-tasks-with-xdg-zdotdir-environment.md) - ユーザータスクは専用ユーザーとXDG/ZDOTDIR環境で実行する
- [0004-use-vagrant-provision-as-verification.md](0004-use-vagrant-provision-as-verification.md) - 検証はVagrant provisionで行う
- [0005-prepare-agent-ready-issues.md](0005-prepare-agent-ready-issues.md) - agentが実装できるIssueに整えるプロセスを定める
- [0006-prefer-idempotent-vendor-package-sources.md](0006-prefer-idempotent-vendor-package-sources.md) - ベンダーパッケージ導入は冪等に検査できる方法を優先する
- [0007-use-ubuntu-docker-packages.md](0007-use-ubuntu-docker-packages.md) - DockerはUbuntuのdocker.ioパッケージを使う
- [0008-structure-apt-repository-registration.md](0008-structure-apt-repository-registration.md) - aptリポジトリ登録とパッケージ導入を分離して構成する
