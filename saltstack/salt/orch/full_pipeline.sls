# Full 4-Agent Orchestration Pipeline
# ====================================
# Execute: salt-run state.orchestrate orch.full_pipeline pillar='{"task_description": "..."}'
#
# Pipeline: ping -> research.think -> research.execute -> reviewer.review
#           -> action.execute -> reviewer.validate -> reporter.report -> final_status

{% set task = pillar.get('task_description', 'Analyze system health and recommend improvements') %}

# Step 1: Verify all agents are online
check_agents:
  salt.function:
    - name: test.ping
    - tgt: '*'

# Step 2: Research agent thinks about the task
research_think:
  salt.function:
    - name: agent.think
    - tgt: 'agent_role:research'
    - tgt_type: grain
    - arg:
      - '{{ task }}'
    - require:
      - salt: check_agents

# Step 3: Research agent executes its research
research_execute:
  salt.function:
    - name: agent.execute
    - tgt: 'agent_role:research'
    - tgt_type: grain
    - arg:
      - '{{ task }}'
    - require:
      - salt: research_think

# Step 4: Reviewer agent reviews the research findings
review_research:
  salt.function:
    - name: agent.execute
    - tgt: 'agent_role:reviewer'
    - tgt_type: grain
    - arg:
      - 'Review research findings for: {{ task }}'
    - require:
      - salt: research_execute

# Step 5: Action agent executes based on reviewed findings
action_execute:
  salt.function:
    - name: agent.execute
    - tgt: 'agent_role:action'
    - tgt_type: grain
    - arg:
      - 'Execute remediation for: {{ task }}'
    - require:
      - salt: review_research

# Step 6: Reviewer validates the action results
validate_action:
  salt.function:
    - name: agent.execute
    - tgt: 'agent_role:reviewer'
    - tgt_type: grain
    - arg:
      - 'Validate action results for: {{ task }}'
    - require:
      - salt: action_execute

# Step 7: Reporter generates the final report
generate_report:
  salt.function:
    - name: agent.execute
    - tgt: 'agent_role:reporter'
    - tgt_type: grain
    - arg:
      - 'Generate final report for: {{ task }}'
    - require:
      - salt: validate_action

# Step 8: Final status from all agents
final_status:
  salt.function:
    - name: agent.status
    - tgt: '*'
    - require:
      - salt: generate_report
