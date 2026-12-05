FROM ubuntu:24.04

RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
       openssh-server openssh-client rsyslog sudo ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /run/sshd \
    && useradd --create-home --shell /bin/bash labuser \
    && passwd -l labuser \
    && printf '%s\n' 'PasswordAuthentication no' 'PermitRootLogin no' \
       > /etc/ssh/sshd_config.d/90-lab.conf

COPY start.sh /usr/local/bin/start-lab-endpoint
RUN chmod 0755 /usr/local/bin/start-lab-endpoint
ENTRYPOINT ["/usr/local/bin/start-lab-endpoint"]
