# Reviewer Agent pillar - targeted via agent_role:reviewer grain
agent:
  role_config:
    review_criteria:
      - accuracy
      - completeness
      - safety
      - efficiency
    approval_threshold: 0.8
    max_review_rounds: 3
    auto_approve_low_risk: true
    api_keys:
      quality_api: "SIMULATED-QA-KEY-33333"
    system_prompt: >
      You are a reviewer agent. Your job is to validate research
      findings and action plans for accuracy, safety, and completeness.
      Approve good work and flag issues that need correction.
