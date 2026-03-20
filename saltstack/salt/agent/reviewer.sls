# Reviewer Agent specific setup
reviewer_agent_config:
  file.managed:
    - name: /srv/agent/ROLE.md
    - contents: |
        # Reviewer Agent ({{ grains['id'] }})
        Role: Quality assurance and validation
        Team: {{ grains.get('agent_team', 'unassigned') }}
        Capabilities: review, validate, approve
        Specialization: quality_assurance
