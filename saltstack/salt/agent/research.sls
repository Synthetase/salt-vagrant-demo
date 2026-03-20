# Research Agent specific setup
research_agent_config:
  file.managed:
    - name: /srv/agent/ROLE.md
    - contents: |
        # Research Agent ({{ grains['id'] }})
        Role: Information gathering and analysis
        Team: {{ grains.get('agent_team', 'unassigned') }}
        Capabilities: search, summarize, extract
        Specialization: information_gathering
