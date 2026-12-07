# masarakki-cookbooks

## 構成

Playbook はマシン種別、Role は関心事を表します。設定は、それを必要とする最も狭い責務の Role に置いてください。

| Playbook | 対象 | 適用する Role |
| --- | --- | --- |
| `laptop.yml` | laptop | `commons`, `laptop`, `client`, `developer` |
| `desktop.yml` | desktop | `commons`, `desktop`, `client`, `developer` |
| `storage.yml` | storage | `commons`, `storage` |

| Role | 責務 |
| --- | --- |
| `commons` | 全マシン共通の OS 基盤。ユーザー、ロケール、apt リポジトリ/鍵、基本パッケージ、システム設定 |
| `client` | desktop/laptop 共通のユーザー環境とアプリ。zsh/prezto、XDG、GUI アプリ、IME、snap |
| `developer` | desktop/laptop 共通の開発環境。ビルドツール、git/gh、anyenv、GitHub バイナリ、開発用リポジトリ |
| `desktop` | desktop 固有の設定とアプリ。Steam など |
| `laptop` | laptop 固有のハードウェア設定。キーボードなど |
| `storage` | storage サーバー機能。RAID、ユーザーディレクトリ、Samba |

### 配置ルール

- 全マシンで必要な設定は `commons` に置きます。
- desktop/laptop 共通のクライアント機能は `client`、開発機能は `developer` に置きます。
- 特定のマシン種別でしか使わない設定は `desktop`、`laptop`、`storage` に置きます。
- 既存 Role のどれにも当てはまらない場合は、独立した関心事の Role を追加します。何でも集める `host` Role は作りません。

## test

    $ vagrant provision

## production

add to /etc/ansible/hosts

    [storage]
    xxx.xxx.xxx.xxx

## tailscale

`tailscaled` はインストール・有効化されますが、認証は状態を持つため自動化しません。
各マシンで手動で実行してください。

    $ sudo tailscale up

## github binaries

The developer role installs a daily systemd timer that updates `ghq` and
`pinact` from GitHub Releases.

    $ sudo /opt/github-binaries/update.py --dry-run
    $ sudo /opt/github-binaries/update.py
    $ journalctl -u github-binaries.service

State is stored in `/var/lib/github-binaries/state.json`.

## fonts

HackGen フォント一式を `/usr/share/fonts/truetype/hackgen` にインストールします。
コンソールでは HackGen35 Console を使用します。
フォント本体はリポジトリに同梱せず、GitHub Releases から取得します。
HackGen は SIL Open Font License 1.1 で配布されています。
