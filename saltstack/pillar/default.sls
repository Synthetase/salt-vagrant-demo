# Shared agent configuration - all agents receive this
agent:
  framework_version: "0.1.0"
  team: alpha
  coordinator: saltmaster.local
  event_prefix: "agent"
  task_dir: /srv/agent/tasks
  result_dir: /srv/agent/results
  max_concurrent_tasks: 1
  thinking_time_seconds: 2

  # LLM Integration Toggle
  # Set enabled: true and provide an api_key to use real LLM calls
  # When disabled, agent.think() and agent.execute() use simulated responses
  llm:
    enabled: false
    provider: anthropic
    model: claude-sonnet-4-6
    api_key: ""
    max_tokens: 1024
    temperature: 0.7
