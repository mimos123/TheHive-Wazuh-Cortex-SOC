#!/bin/sh
set -eu

# Keys are generated on first container startup; no private keys are shipped.
ssh-keygen -A
rsyslogd
exec /usr/sbin/sshd -D -e
