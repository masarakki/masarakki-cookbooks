# masarakki-cookbooks

## test

    $ vagrant provision

## production

add to /etc/ansible/hosts

    [storage]
    xxx.xxx.xxx.xxx

## github binaries

The developer role installs a daily systemd timer that updates managed Go
command-line tools from GitHub Releases.

    $ sudo /usr/local/libexec/github-binaries/update.py --dry-run
    $ sudo /usr/local/libexec/github-binaries/update.py
    $ journalctl -u github-binaries.service

State is stored in `/var/lib/github-binaries/state.json`.
