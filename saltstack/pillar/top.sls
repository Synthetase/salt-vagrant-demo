base:
  '*':
    - default
  'agent_role:research':
    - match: grain
    - research_agent
  'agent_role:action':
    - match: grain
    - action_agent
  'agent_role:reviewer':
    - match: grain
    - reviewer_agent
  'agent_role:reporter':
    - match: grain
    - reporter_agent
