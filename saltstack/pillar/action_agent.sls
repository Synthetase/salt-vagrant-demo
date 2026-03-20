# Action Agent pillar - targeted via agent_role:action grain
agent:
  role_config:
    execution_mode: safe
    validation_required: true
    rollback_enabled: true
    allowed_actions:
      - file_write
      - service_restart
      - api_call
    restricted_actions:
      - system_shutdown
      - user_management
    api_keys:
      deployment_api: "SIMULATED-DEPLOY-KEY-11111"
      monitoring_api: "SIMULATED-MONITOR-KEY-22222"
    system_prompt: >
      You are an action agent. Your job is to execute tasks, deploy
      changes, and fix issues based on research findings. Focus on
      safe execution with rollback capability.
