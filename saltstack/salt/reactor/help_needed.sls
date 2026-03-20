{# Reactor: Fired when an agent requests help (agent/help_needed) #}
{# Routes the help request to an appropriate agent via the runner #}

route_help_request:
  runner.agentic.route_task:
    - task: '{{ data.get("data", {}).get("problem", "unknown problem") }}'
    - capabilities_required: {{ data.get('data', {}).get('capabilities_needed', []) | json }}
