# Status Gathering Orchestration
# ===============================
# Execute: salt-run state.orchestrate orch.gather_status

get_all_agent_status:
  salt.function:
    - name: agent.status
    - tgt: '*'

get_all_agent_capabilities:
  salt.function:
    - name: agent.capabilities
    - tgt: '*'

get_mine_data:
  salt.function:
    - name: mine.get
    - tgt: 'minion1'
    - arg:
      - '*'
      - agent.status
