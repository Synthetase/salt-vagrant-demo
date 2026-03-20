# Action Agent specific setup
action_agent_config:
  file.managed:
    - name: /srv/agent/ROLE.md
    - contents: |
        # Action Agent ({{ grains['id'] }})
        Role: Task execution and deployment
        Team: {{ grains.get('agent_team', 'unassigned') }}
        Capabilities: execute, deploy, fix
        Specialization: task_execution
