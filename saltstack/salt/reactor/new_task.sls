{# Reactor: Fired when a new task is submitted (agent/new_task) #}
{# Starts the full orchestration pipeline via the runner #}

start_orchestration:
  runner.agentic.orchestrate:
    - task_description: '{{ data.get("data", {}).get("task", "No task description provided") }}'
