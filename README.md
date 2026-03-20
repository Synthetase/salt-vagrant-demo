# SaltStack as Agentic AI Orchestrator

A proof-of-concept demonstrating how SaltStack's native infrastructure primitives can serve as the orchestration backbone for coordinating a team of AI agents.

## The Idea

What if the infrastructure you already have — the event bus, configuration management, remote execution — could double as the nervous system for an AI agent team? SaltStack's architecture maps surprisingly well onto the patterns needed for multi-agent coordination:

| Salt Feature | Agent Pattern | How It's Used |
|---|---|---|
| **Event Bus** | Inter-agent messaging | Agents fire events when tasks complete, need help, or have messages |
| **Reactor** | Event-driven triggers | Automatically routes tasks between agents when events fire |
| **Orchestration Runner** | Multi-step workflows | Coordinates sequential research → review → action → report pipeline |
| **Mine** | Shared agent memory | Agents publish their status; others query it without direct calls |
| **Peer Communication** | Direct agent-to-agent | Research agent can delegate tasks directly to Action agent |
| **Grains** | Agent identity | Each minion declares its role, capabilities, and specialization |
| **Pillar** | Per-agent config | Role-specific settings, API keys, system prompts — grain-targeted |
| **Beacons** | Environmental sensing | File watches trigger events when new tasks appear |
| **Custom Modules** | Agent skills | `agent.think()`, `agent.execute()`, `agent.delegate()` |
| **Custom Runners** | Coordinator brain | `agentic.orchestrate()`, `agentic.team_status()` |
| **Salt API** | External interface | REST API for submitting tasks from outside the cluster |

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                        SALT MASTER                               │
│  ┌───────────┐  ┌──────────┐  ┌───────────┐  ┌───────────────┐ │
│  │  Reactor   │  │   Mine   │  │  Salt API │  │    Runner:    │ │
│  │  Engine    │  │ (Shared  │  │  (REST)   │  │  agentic.py   │ │
│  │           │  │  Memory) │  │  :8000    │  │ (Coordinator) │ │
│  └─────┬─────┘  └────┬─────┘  └─────┬─────┘  └───────┬───────┘ │
│        │              │              │                 │         │
│        └──────────────┴──────────────┴─────────────────┘         │
│                          EVENT BUS                               │
└───────┬──────────┬──────────┬──────────┬─────────────────────────┘
        │          │          │          │
   ┌────▼────┐ ┌──▼─────┐ ┌──▼─────┐ ┌──▼──────┐
   │ minion1 │ │ minion2│ │ minion3│ │ minion4 │
   │Research │ │ Action │ │Reviewer│ │Reporter │
   │ Agent   │ │ Agent  │ │ Agent  │ │ Agent   │
   │         │ │        │ │        │ │         │
   │search   │ │execute │ │review  │ │format   │
   │summarize│ │deploy  │ │validate│ │report   │
   │extract  │ │fix     │ │approve │ │notify   │
   └─────────┘ └────────┘ └────────┘ └─────────┘
```

### The 4 Agents

- **Research Agent (minion1)** — Gathers information, searches sources, extracts data, and produces structured summaries. First in the pipeline.
- **Action Agent (minion2)** — Executes tasks, deploys changes, and applies fixes based on research findings and reviewed plans.
- **Reviewer Agent (minion3)** — Validates research quality and action results against criteria (accuracy, completeness, safety). Acts as a quality gate.
- **Reporter Agent (minion4)** — Formats results into reports, generates summaries with metrics and timelines, and distributes notifications.

### Workflow Pipeline

```
New Task → Research Agent (think + execute)
               ↓
         Reviewer Agent (review findings)
               ↓
         Action Agent (think + execute)
               ↓
         Reviewer Agent (validate results)
               ↓
         Reporter Agent (generate report)
               ↓
         Workflow Complete (results persisted)
```

## Prerequisites

- [Vagrant](https://www.vagrantup.com/) >= 2.0
- [VirtualBox](https://www.virtualbox.org/) >= 6.0
- ~6 GB free RAM (2 GB master + 1 GB × 4 minions)
- ~10 GB free disk space

## Quick Start

```bash
# 1. Clone and start the cluster
git clone <repo-url>
cd salt-vagrant-demo
vagrant up

# 2. SSH into the master
vagrant ssh master

# 3. Sync custom modules and run the demo
sudo bash /vagrant/scripts/demo.sh
```

The demo script walks through all features step by step with colored output.

## Detailed Walkthrough

### 1. Sync Custom Modules

Salt auto-syncs custom modules from `_modules/`, `_runners/`, and `_grains/` under the file roots. Force a sync:

```bash
sudo salt '*' saltutil.sync_all
```

### 2. Verify Agent Identity

Each minion declares its role via static grains in its config, augmented by dynamic grains from `_grains/agent_identity.py`:

```bash
sudo salt '*' grains.item agent_role capabilities specialization agent_version
```

### 3. Check Agent Status

The `agent.status()` function reads from a local state file. All agents start idle:

```bash
sudo salt '*' agent.status
```

### 4. Check Pillar Targeting

Each role receives different pillar data — the research agent gets search config, the action agent gets execution constraints:

```bash
sudo salt 'minion1' pillar.get agent:role_config   # search_depth, max_sources, ...
sudo salt 'minion2' pillar.get agent:role_config   # execution_mode, allowed_actions, ...
sudo salt 'minion3' pillar.get agent:role_config   # review_criteria, approval_threshold, ...
sudo salt 'minion4' pillar.get agent:role_config   # output_formats, notification_channels, ...
```

### 5. Agent Thinking

The `agent.think()` function simulates (or calls an LLM for) reasoning about a task:

```bash
sudo salt 'minion1' agent.think "Investigate high CPU usage on web servers"
```

Returns structured output: `thought_process`, `conclusion`, `next_steps`.

### 6. Run Orchestration

**Simple 2-agent pipeline (research → action):**

```bash
sudo salt-run state.orchestrate orch.research_and_act \
  pillar='{"task_description": "Investigate high CPU usage"}'
```

**Full 4-agent pipeline (research → review → action → validate → report):**

```bash
sudo salt-run state.orchestrate orch.full_pipeline \
  pillar='{"task_description": "Analyze and optimize database query performance"}'
```

### 7. Shared State via Mine

Agents publish their status to the mine. Query it from any minion:

```bash
sudo salt 'minion1' mine.update
sudo salt 'minion1' mine.get '*' agent.status
```

### 8. Direct Agent-to-Agent Communication

The research agent can delegate a task to the action agent via peer publish:

```bash
sudo salt 'minion1' agent.delegate minion2 "Deploy fix for CPU issue"
```

### 9. Event-Driven Pipeline

Fire an event manually and watch the reactor route it:

```bash
# In terminal 1: watch events
sudo salt-run state.event pretty=True

# In terminal 2: fire a new task event
sudo salt 'minion1' event.fire_master '{"task": "Emergency disk check"}' 'agent/new_task'
```

The reactor picks up `agent/new_task` events and starts orchestration automatically.

### 10. Salt REST API

From the host machine (port 8000 is forwarded):

```bash
./scripts/submit_task.sh "Optimize database queries"
```

Or manually:

```bash
# Get auth token
TOKEN=$(curl -s -X POST http://localhost:8000/login \
  -H 'Content-Type: application/json' \
  -d '{"username": "saltdev", "password": "saltdev", "eauth": "pam"}' \
  | jq -r '.return[0].token')

# Submit task
curl -s -X POST http://localhost:8000 \
  -H "X-Auth-Token: $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"client": "runner", "fun": "agentic.orchestrate",
       "task_description": "Investigate memory leak in production"}'
```

### 11. Runner Commands

The `agentic` runner provides master-side coordination:

```bash
sudo salt-run agentic.team_status              # See all agents
sudo salt-run agentic.submit_task "New task"   # Queue a task
sudo salt-run agentic.get_results              # View completed workflows
sudo salt-run agentic.route_task "Deploy fix" capabilities_required='["execute", "deploy"]'
```

## Enabling Real LLM Calls

By default, `agent.think()` and `agent.execute()` use simulated responses (Python logic + sleep). To wire in real LLM calls via the Claude API:

### 1. Install the Anthropic SDK on minions

```bash
sudo salt '*' cmd.run 'pip3 install anthropic'
```

### 2. Update pillar with API key

Edit `saltstack/pillar/default.sls`:

```yaml
agent:
  llm:
    enabled: true
    provider: anthropic
    model: claude-sonnet-4-6
    api_key: "sk-ant-your-key-here"
    max_tokens: 1024
    temperature: 0.7
```

### 3. Refresh pillar and test

```bash
sudo salt '*' saltutil.refresh_pillar
sudo salt 'minion1' pillar.get agent:llm:enabled   # Should return True
sudo salt 'minion1' agent.think "Analyze system performance"  # Now calls Claude
```

Each agent role has a `system_prompt` in its pillar that shapes the LLM's behavior (e.g., research agent focuses on gathering information, action agent focuses on execution).

## Project Structure

```
salt-vagrant-demo/
├── Vagrantfile                          # 5 VMs: master + 4 agent minions
├── README.md                            # This file
├── scripts/
│   ├── demo.sh                          # End-to-end demo walkthrough
│   └── submit_task.sh                   # Salt API task submission
└── saltstack/
    ├── etc/
    │   ├── master                       # Master config (reactor, API, peer, mine)
    │   ├── minion1                      # Research agent config
    │   ├── minion2                      # Action agent config
    │   ├── minion3                      # Reviewer agent config
    │   └── minion4                      # Reporter agent config
    ├── keys/                            # Pre-generated Salt key pairs
    ├── pillar/
    │   ├── top.sls                      # Grain-targeted pillar assignment
    │   ├── default.sls                  # Shared config + LLM toggle
    │   ├── research_agent.sls           # Research role config
    │   ├── action_agent.sls             # Action role config
    │   ├── reviewer_agent.sls           # Reviewer role config
    │   └── reporter_agent.sls           # Reporter role config
    └── salt/
        ├── top.sls                      # State targeting
        ├── common/
        │   ├── init.sls
        │   └── packages.sls             # Shared packages
        ├── agent/
        │   ├── init.sls                 # Agent dirs + module sync
        │   ├── research.sls             # Research agent state
        │   ├── action.sls               # Action agent state
        │   ├── reviewer.sls             # Reviewer agent state
        │   └── reporter.sls             # Reporter agent state
        ├── orch/
        │   ├── full_pipeline.sls        # 4-agent orchestration
        │   ├── research_and_act.sls     # 2-agent orchestration
        │   └── gather_status.sls        # Status collection
        ├── reactor/
        │   ├── task_complete.sls        # Phase routing on completion
        │   ├── help_needed.sls          # Help request routing
        │   └── new_task.sls             # New task → orchestration
        ├── _modules/
        │   └── agent.py                 # Agent execution module
        ├── _runners/
        │   └── agentic.py               # Master coordinator runner
        └── _grains/
            └── agent_identity.py        # Dynamic agent grains
```

## How It Works — Deep Dive

### Custom Execution Module (`_modules/agent.py`)

This is the "brain" that runs on each minion. Key functions:

- **`agent.think(task)`** — Checks `pillar[agent:llm:enabled]`. If true, calls the Anthropic API with a role-specific system prompt. If false, uses a dispatch table of simulation functions per role. Returns `{thought_process, conclusion, next_steps}`.

- **`agent.execute(task, plan)`** — Same LLM/simulation toggle. Updates agent state to `busy`, performs the execution, saves results to `/srv/agent/results/`, fires `agent/task_complete` on the event bus, then returns to `idle`.

- **`agent.delegate(target, task)`** — Uses `publish.publish` to call `agent.think` on another minion directly (peer communication).

- **`agent.status()`** — Reads from `/var/cache/salt/agent_state.json`. Published to the mine every 10 seconds.

### Custom Runner (`_runners/agentic.py`)

This is the "coordinator" that runs on the master. Key functions:

- **`agentic.orchestrate(task)`** — Creates a workflow ID, then sequentially calls each agent role using `salt.client.LocalClient()` with grain targeting. Produces a full audit trail with timestamps.

- **`agentic.team_status()`** — Calls `agent.status` and `agent.capabilities` on all minions, returns a consolidated view.

- **`agentic.route_task(task, capabilities)`** — Finds the best agent by matching required capabilities against grain data.

### Reactor System

Three reactor SLS files watch for events:

1. **`agent/task_complete`** — Routes to the next agent in the pipeline based on which role completed (research → reviewer → action → reporter).
2. **`agent/help_needed`** — Calls `agentic.route_task` to find an available agent.
3. **`agent/new_task`** — Starts `agentic.orchestrate` for the submitted task.

### Orchestration States

SLS files under `orch/` define explicit multi-step workflows with `require` dependencies, executed via `salt-run state.orchestrate`. This gives deterministic ordering vs. the reactor's event-driven approach.

## Customization

### Adding a New Agent Role

1. Add a new minion entry to the `Vagrantfile` array
2. Create `saltstack/etc/minion5` with appropriate grains
3. Generate keys: `openssl genrsa -out saltstack/keys/minion5.pem 2048 && openssl rsa -in saltstack/keys/minion5.pem -pubout -out saltstack/keys/minion5.pub`
4. Add the key to the master's `seed_master` in `Vagrantfile`
5. Create a pillar file `saltstack/pillar/new_role_agent.sls`
6. Add grain targeting to `saltstack/pillar/top.sls` and `saltstack/salt/top.sls`
7. Add simulation functions in `_modules/agent.py` (`_simulate_think_newrole`, `_simulate_execute_newrole`)
8. Update the orchestration states if needed

### Modifying the Pipeline

Edit `saltstack/salt/orch/full_pipeline.sls` to change the workflow sequence. Each step uses `require` to enforce ordering — add, remove, or reorder steps as needed.

### Changing Simulation Behavior

The dispatch tables `_THINK_DISPATCH` and `_EXECUTE_DISPATCH` in `agent.py` map roles to simulation functions. Modify these to change what simulated agents "think" and "do".
