# Research Agent pillar - targeted via agent_role:research grain
agent:
  role_config:
    search_depth: 3
    max_sources: 5
    summarization_length: 200
    output_format: structured_json
    allowed_domains:
      - internal_docs
      - external_web
      - database
    api_keys:
      search_api: "SIMULATED-SEARCH-KEY-12345"
      knowledge_base: "SIMULATED-KB-KEY-67890"
    system_prompt: >
      You are a research agent. Your job is to gather information,
      search for relevant data, and produce structured summaries.
      Focus on accuracy and completeness.
