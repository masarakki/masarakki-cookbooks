# リポジトリのガイドライン

## 構成

- ルートの `laptop.yml`、`desktop.yml`、`storage.yml` が Playbook です。トップレベルの `commons/`、`client/`、`developer/`、`laptop/`、`desktop/`、`storage/` が Ansible ロールです。
- Playbook はマシン種別、Role は関心事として分割します。設定は、それを必要とする最も狭い責務の Role に置いてください。
- 各 Role の責務は次のとおりです。
  - `commons`: 全マシン共通の OS 基盤。ユーザー、ロケール、apt リポジトリ/鍵、基本パッケージ、システム設定
  - `client`: desktop/laptop 共通のユーザー環境とアプリ。zsh/prezto、XDG、GUI アプリ、IME、snap
  - `developer`: desktop/laptop 共通の開発環境。ビルドツール、git/gh、anyenv、GitHub バイナリ、開発用リポジトリ
  - `desktop`: desktop 固有の設定とアプリ。Steam など
  - `laptop`: laptop 固有のハードウェア設定。キーボードなど
  - `storage`: storage サーバー機能。RAID、ユーザーディレクトリ、Samba
- 何でも集める `host` Role は作りません。既存 Role に当てはまらない設定は、独立した関心事の Role に分けてください。
- ロールには `defaults/`、`vars/`、`handlers/` はありません。設定は Playbook の `vars` とタスクファイルに直接記述されています。
- `Vagrantfile` にはテスト用 VM である `laptop`、`desktop`、`storage` が定義され、それぞれ同名の Playbook に対応しています。`storage` VM は `.vagrant/disks/` 配下にディスクを作成します。

## ADR

- 設計・運用の判断前に `docs/adr/README.md` と関連する `Accepted` ADR を確認する。
- 既存の決定を変更・追加する場合は `docs/adr/` に ADR を作成または更新する。置き換える場合は旧 ADR を `Superseded` にする。

## コマンド

- 新規チェックアウト時は `ansible-galaxy install -r requirements.yml` を実行してください。`ahharu.mdadm` と `bertvv.samba` は外部ロールで、`roles/` は gitignore されています。
- 検証は `vagrant provision`（README 参照）で行います。特定の VM のみを対象にする場合は `vagrant provision laptop` / `vagrant provision desktop` / `vagrant provision storage` を使ってください。
- lint、test、formatter、typecheck、CI の設定はありません。Vagrant のプロビジョニングが唯一の検証手段です。

## 規約と注意点

- Playbook では `become: true` を使用します。ユーザー固有のタスクは `loop_var: user` で `users` をループ処理します。`anyenvs` や `prezto_plugins` などのユーザーごとのオプションは Playbook の `users` エントリに記述してください。
- ユーザーごとのタスクブロックでは `become_user: "{{ user.name }}"` と、`ZDOTDIR` および `XDG_*` を含む `environment` ブロックを設定します。新しいユーザータスクは必ずこのブロック内に記述してください。
- `$HOME`、`$ZDOTDIR`、`$XDG_CONFIG_HOME` などのパスは Jinja 式ではなく、リモートシェルの変数として意図的にそのまま記述しています。このスタイルを維持してください。
- `storage/filter_plugins/append.py` がカスタムフィルタ `append` を提供します。これは RAID デバイス名を作成するために `storage.devices | map('append', '1')` で使用されています。
- `storage.yml` では `/dev/sdb`〜`/dev/sdg` を列挙していますが、`Vagrantfile` は 8 台のディスクを接続します。ストレージデバイスを変更する場合は両方を同時に変更してください。
