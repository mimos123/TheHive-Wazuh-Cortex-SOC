#!/bin/bash
# Start the services an ordinary Linux host would run, then keep the container alive.
set -e
: "${LAB_ACCOUNT_PASSWORD:?Set LAB_ACCOUNT_PASSWORD}"
case "$LAB_ACCOUNT_PASSWORD" in *[!A-Za-z0-9_-]*|"") echo "Invalid lab password format" >&2; exit 1;; esac
printf "dbadmin:%s\njmartin:%s\n" "$LAB_ACCOUNT_PASSWORD" "$LAB_ACCOUNT_PASSWORD" | chpasswd
unset LAB_ACCOUNT_PASSWORD
rsyslogd
mkdir -p /run/sshd && /usr/sbin/sshd
# Once the Wazuh agent has been installed, start it again after a container restart.
[ -x /var/ossec/bin/wazuh-control ] && /var/ossec/bin/wazuh-control start
exec tail -F /var/log/auth.log
