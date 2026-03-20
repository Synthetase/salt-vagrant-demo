{# Reactor: Fired when an agent completes a task (agent/task_complete) #}
{# Routes the workflow to the next phase based on which role completed #}

{% set agent_role = data.get('data', {}).get('agent_role', '') %}

{% if agent_role == 'research' %}
{# Research done -> hand off to reviewer #}
hand_off_to_reviewer:
  local.agent.execute:
    - tgt: 'agent_role:reviewer'
    - tgt_type: grain
    - arg:
      - 'Review research findings for task {{ data["data"].get("task_id", "unknown") }}'

{% elif agent_role == 'reviewer' %}
{# Reviewer done -> hand off to action agent #}
hand_off_to_action:
  local.agent.execute:
    - tgt: 'agent_role:action'
    - tgt_type: grain
    - arg:
      - 'Execute based on reviewed findings for task {{ data["data"].get("task_id", "unknown") }}'

{% elif agent_role == 'action' %}
{# Action done -> hand off to reporter #}
hand_off_to_reporter:
  local.agent.execute:
    - tgt: 'agent_role:reporter'
    - tgt_type: grain
    - arg:
      - 'Generate report for task {{ data["data"].get("task_id", "unknown") }}'

{% elif agent_role == 'reporter' %}
{# Reporter done -> log the final workflow result #}
log_workflow_complete:
  runner.agentic.log_result:
    - task_id: '{{ data["data"].get("task_id", "unknown") }}'
    - result: {{ data['data'].get('result', {}) | json }}
{% endif %}
