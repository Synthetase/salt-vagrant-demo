#!/bin/bash
# =============================================================================
# SaltStack Agentic AI Orchestration - Demo Script
# =============================================================================
# Run this on the Salt master VM: vagrant ssh master, then sudo bash /vagrant/scripts/demo.sh
# Or from host: vagrant ssh master -c "sudo bash /vagrant/scripts/demo.sh"
# =============================================================================

set -e

BOLD='\033[1m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

step() {
    echo ""
    echo -e "${BOLD}${CYAN}=== Step $1: $2 ===${NC}"
    echo ""
}

success() {
    echo -e "${GREEN}$1${NC}"
}

info() {
    echo -e "${YELLOW}$1${NC}"
}

echo -e "${BOLD}${GREEN}"
echo "  ____        _ _   ____  _             _      "
echo " / ___|  __ _| | |_/ ___|| |_ __ _  ___| | __  "
echo " \\___ \\ / _\` | | __\\___ \\| __/ _\` |/ __| |/ /  "
echo "  ___) | (_| | | |_ ___) | || (_| | (__|   <   "
echo " |____/ \\__,_|_|\\__|____/ \\__\\__,_|\\___|_|\\_\\  "
echo ""
echo "    Agentic AI Orchestration Demo"
echo "    4-Agent Team: Research + Action + Reviewer + Reporter"
echo -e "${NC}"
echo ""

# -------------------------------------------------------------------
step 1 "Sync custom modules to all minions"
# -------------------------------------------------------------------
info "Syncing _modules/agent.py, _runners/agentic.py, _grains/agent_identity.py ..."
salt '*' saltutil.sync_all
success "All custom modules synced."

# -------------------------------------------------------------------
step 2 "Check agent identities (grains)"
# -------------------------------------------------------------------
info "Each minion declares its role, capabilities, and specialization via grains."
salt '*' grains.item agent_role capabilities specialization agent_version agent_framework

# -------------------------------------------------------------------
step 3 "Check agent status"
# -------------------------------------------------------------------
info "All agents should report 'idle' status."
salt '*' agent.status

# -------------------------------------------------------------------
step 4 "Check agent capabilities"
# -------------------------------------------------------------------
info "Each agent advertises what it can do."
salt '*' agent.capabilities

# -------------------------------------------------------------------
step 5 "Check pillar data per role"
# -------------------------------------------------------------------
info "Pillar targeting gives each role different configuration."
salt '*' pillar.get agent:role_config

# -------------------------------------------------------------------
step 6 "Team status via runner (master-side view)"
# -------------------------------------------------------------------
info "The agentic runner provides a consolidated team overview."
salt-run agentic.team_status

# -------------------------------------------------------------------
step 7 "Run simple 2-agent orchestration (research -> action)"
# -------------------------------------------------------------------
info "Running orch.research_and_act with a sample task..."
salt-run state.orchestrate orch.research_and_act \
    pillar='{"task_description": "Investigate high CPU usage on web servers"}'
success "2-agent orchestration complete."

# -------------------------------------------------------------------
step 8 "Run full 4-agent orchestration pipeline"
# -------------------------------------------------------------------
info "Running orch.full_pipeline: research -> review -> action -> validate -> report"
salt-run state.orchestrate orch.full_pipeline \
    pillar='{"task_description": "Analyze and optimize database query performance"}'
success "4-agent orchestration pipeline complete."

# -------------------------------------------------------------------
step 9 "Query mine for shared agent state"
# -------------------------------------------------------------------
info "The mine allows agents to see each other's status without direct communication."
salt 'minion1' mine.update
sleep 2
salt 'minion1' mine.get '*' agent.status

# -------------------------------------------------------------------
step 10 "Test direct agent-to-agent delegation"
# -------------------------------------------------------------------
info "Research agent delegates a task directly to the Action agent via peer publish."
salt 'minion1' agent.delegate minion2 "Deploy fix for high CPU issue"

# -------------------------------------------------------------------
step 11 "Test agent messaging on event bus"
# -------------------------------------------------------------------
info "Agent sends a message on the Salt event bus."
salt 'minion1' agent.respond "Research complete, findings ready for review" target=minion3

# -------------------------------------------------------------------
step 12 "Test help request (fires event for reactor)"
# -------------------------------------------------------------------
info "Agent requests help - the reactor will route this to an appropriate agent."
salt 'minion2' agent.request_help "Cannot connect to monitoring API"

# -------------------------------------------------------------------
step 13 "Submit a task via the runner"
# -------------------------------------------------------------------
info "The runner accepts tasks and fires events for the reactor pipeline."
salt-run agentic.submit_task "Emergency: disk space critical on production servers" priority=high

# -------------------------------------------------------------------
step 14 "Query workflow results"
# -------------------------------------------------------------------
info "Retrieving all completed workflow results..."
salt-run agentic.get_results

# -------------------------------------------------------------------
step 15 "Gather full status via orchestration"
# -------------------------------------------------------------------
salt-run state.orchestrate orch.gather_status

echo ""
echo -e "${BOLD}${GREEN}=== Demo Complete ===${NC}"
echo ""
echo "What was demonstrated:"
echo "  - Custom execution module (agent.py) with think/execute/delegate/respond"
echo "  - Custom runner (agentic.py) with orchestrate/team_status/submit_task"
echo "  - Grain-based agent identity and pillar-targeted configuration"
echo "  - Mine for shared agent state"
echo "  - Peer communication for direct agent-to-agent delegation"
echo "  - Event bus for inter-agent messaging"
echo "  - Reactor for event-driven workflow triggers"
echo "  - Orchestration states for multi-step coordinated workflows"
echo ""
echo "To watch events in real-time, run in another terminal:"
echo "  sudo salt-run state.event pretty=True"
echo ""
echo "To submit tasks via the Salt REST API (from host):"
echo "  ./scripts/submit_task.sh \"Your task description here\""
echo ""
