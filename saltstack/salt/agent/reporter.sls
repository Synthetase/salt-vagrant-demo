# Reporter Agent specific setup
reporter_agent_config:
  file.managed:
    - name: /srv/agent/ROLE.md
    - contents: |
        # Reporter Agent ({{ grains['id'] }})
        Role: Communication and reporting
        Team: {{ grains.get('agent_team', 'unassigned') }}
        Capabilities: format, report, notify
        Specialization: communication
