base:
  '*':
    - common
    - agent
  'agent_role:research':
    - match: grain
    - agent.research
  'agent_role:action':
    - match: grain
    - agent.action
  'agent_role:reviewer':
    - match: grain
    - agent.reviewer
  'agent_role:reporter':
    - match: grain
    - agent.reporter
