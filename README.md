# masarakki-cookbooks

## test

    $ vagrant provision

## production

add to /etc/ansible/hosts

    [storage]
    xxx.xxx.xxx.xxx

## github binaries

The developer role installs a daily systemd timer that updates `ghq` and
`pinact` from GitHub Releases.

    $ sudo /opt/github-binaries/update.py --dry-run
    $ sudo /opt/github-binaries/update.py
    $ journalctl -u github-binaries.service

State is stored in `/var/lib/github-binaries/state.json`.
