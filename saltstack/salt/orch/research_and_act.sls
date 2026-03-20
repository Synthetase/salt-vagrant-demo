# Simple 2-Agent Orchestration: Research -> Action
# ==================================================
# Execute: salt-run state.orchestrate orch.research_and_act pillar='{"task_description": "..."}'

{% set task = pillar.get('task_description', 'Analyze system health') %}

check_agents:
  salt.function:
    - name: test.ping
    - tgt: '*'

research_think:
  salt.function:
    - name: agent.think
    - tgt: 'agent_role:research'
    - tgt_type: grain
    - arg:
      - '{{ task }}'
    - require:
      - salt: check_agents

research_execute:
  salt.function:
    - name: agent.execute
    - tgt: 'agent_role:research'
    - tgt_type: grain
    - arg:
      - '{{ task }}'
    - require:
      - salt: research_think

action_think:
  salt.function:
    - name: agent.think
    - tgt: 'agent_role:action'
    - tgt_type: grain
    - arg:
      - 'Execute based on research findings for: {{ task }}'
    - require:
      - salt: research_execute

action_execute:
  salt.function:
    - name: agent.execute
    - tgt: 'agent_role:action'
    - tgt_type: grain
    - arg:
      - 'Execute remediation for: {{ task }}'
    - require:
      - salt: action_think

final_status:
  salt.function:
    - name: agent.status
    - tgt: '*'
    - require:
      - salt: action_execute
