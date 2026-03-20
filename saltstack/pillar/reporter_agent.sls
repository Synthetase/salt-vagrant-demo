# Reporter Agent pillar - targeted via agent_role:reporter grain
agent:
  role_config:
    output_formats:
      - summary
      - detailed
      - json
    notification_channels:
      - log
      - event_bus
    include_metrics: true
    include_timeline: true
    api_keys:
      notification_api: "SIMULATED-NOTIFY-KEY-44444"
    system_prompt: >
      You are a reporter agent. Your job is to format results,
      generate reports, and notify stakeholders. Focus on clarity,
      actionable insights, and proper formatting.
