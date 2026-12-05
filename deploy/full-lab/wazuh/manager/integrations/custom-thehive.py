#!/usr/bin/env python3
"""Wazuh -> TheHive 5 integration (TP5).

Called by wazuh-integratord for every alert at or above the <level> of the
<integration> block:  custom-thehive <alert_file> <api_key> <hook_url>

It turns the Wazuh alert into a TheHive alert (POST /api/v1/alert) with:
  * sourceRef = the Wazuh alert id, so a given alert can never be created twice;
  * severity derived from the rule level, tags for the rule, agent and MITRE ids;
  * observables taken from the decoded fields (source IP, user, file, hashes...).
The API key is read from the container's THEHIVE_API_KEY variable when the
<api_key> value is "env:THEHIVE_API_KEY" (so it lives in the lab's .env file).
"""
import json
import os
import sys
from datetime import datetime

import requests

PWD = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
LOG_FILE = f'{PWD}/logs/integrations.log'


def log(message):
    with open(LOG_FILE, 'a') as f:
        f.write(f'{datetime.now().isoformat(timespec="seconds")} custom-thehive: {message}\n')


def severity(level):
    """Wazuh levels 0-15 -> TheHive 1 (low) .. 4 (critical)."""
    if level >= 13:
        return 4
    if level >= 10:
        return 3
    if level >= 7:
        return 2
    return 1


def observables(alert):
    agent = alert.get('agent', {})
    data = alert.get('data', {})
    syscheck = alert.get('syscheck', {})
    tag = f"wazuh-agent:{agent.get('id', '000')}"
    found = []

    def add(data_type, value, message, ioc=False):
        if value and all(o['data'] != value for o in found):
            found.append({'dataType': data_type, 'data': str(value), 'message': message,
                          'tags': [tag], 'ioc': ioc})

    add('hostname', agent.get('name'), f"Wazuh agent {agent.get('id')} (monitored endpoint)")
    add('ip', agent.get('ip'), 'IP address of the monitored endpoint')
    add('ip', data.get('srcip'), 'Source IP address of the event')
    for field in ('srcuser', 'dstuser'):
        add('other', data.get(field), f'Account ({field})')
    add('filename', syscheck.get('path'), 'File changed (file integrity monitoring)')
    for hash_field in ('sha256_after', 'md5_after'):
        add('hash', syscheck.get(hash_field), f'File hash ({hash_field})')
    return found


def build(alert):
    rule = alert.get('rule', {})
    agent = alert.get('agent', {})
    level = int(rule.get('level', 0))
    mitre = rule.get('mitre', {})
    timestamp = alert.get('timestamp')
    try:
        date = int(datetime.strptime(timestamp, '%Y-%m-%dT%H:%M:%S.%f%z').timestamp() * 1000)
    except (TypeError, ValueError):
        date = int(datetime.now().timestamp() * 1000)
    rows = [('Rule', f"{rule.get('id')} - {rule.get('description')}"),
            ('Level', level),
            ('Agent', f"{agent.get('name')} ({agent.get('id')}, {agent.get('ip', '-')})"),
            ('Location', alert.get('location')),
            ('Time', timestamp),
            ('MITRE ATT&CK', ', '.join(mitre.get('id', [])) or '-'),
            ('Wazuh alert id', alert.get('id'))]
    description = '| Field | Value |\n|---|---|\n' + '\n'.join(f'| {k} | {v} |' for k, v in rows)
    if alert.get('full_log'):
        description += '\n\n**Original event**\n\n```\n' + alert['full_log'] + '\n```'
    tags = ['wazuh', f"rule:{rule.get('id')}", f"agent:{agent.get('name')}"]
    tags += [f'attack:{t}' for t in mitre.get('id', [])]
    return {
        'type': 'wazuh',
        'source': 'Wazuh SIEM',
        'sourceRef': str(alert.get('id')),
        'title': f"{rule.get('description')} ({agent.get('name')})",
        'description': description,
        'severity': severity(level),
        'date': date,
        'tags': tags,
        'tlp': 2,
        'pap': 2,
        'observables': observables(alert),
    }


def main(args):
    if len(args) < 4:
        log('wrong arguments')
        sys.exit(2)
    alert_file, api_key, hook_url = args[1], args[2], args[3]
    if api_key.startswith('env:'):
        # wazuh-control starts the daemons with a clean environment: read the container's
        # variable from s6-overlay's copy when it is not inherited.
        name = api_key[4:]
        api_key = os.environ.get(name, '')
        if not api_key and os.path.exists(f'/var/run/s6/container_environment/{name}'):
            with open(f'/var/run/s6/container_environment/{name}') as f:
                api_key = f.read().strip()
    if not api_key:
        log('no TheHive API key: set THEHIVE_API_KEY in .env and recreate wazuh.manager')
        sys.exit(1)
    with open(alert_file) as f:
        alert = json.load(f)
    payload = build(alert)
    response = requests.post(f"{hook_url.rstrip('/')}/api/v1/alert", json=payload, timeout=30,
                             headers={'Authorization': f'Bearer {api_key}'})
    log(f"alert {payload['sourceRef']} rule {alert.get('rule', {}).get('id')} -> HTTP {response.status_code}")
    if response.status_code not in (200, 201):
        log(response.text[:300])


if __name__ == '__main__':
    main(sys.argv)
