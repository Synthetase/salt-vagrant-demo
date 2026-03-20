# Base agent setup - applied to all agent minions

agent_task_dir:
  file.directory:
    - name: /srv/agent/tasks
    - makedirs: true

agent_result_dir:
  file.directory:
    - name: /srv/agent/results
    - makedirs: true

agent_log_dir:
  file.directory:
    - name: /srv/agent/logs
    - makedirs: true

sync_agent_modules:
  module.run:
    - name: saltutil.sync_all
