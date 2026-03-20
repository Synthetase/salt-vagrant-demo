#!/bin/bash
# =============================================================================
# Submit a task via the Salt REST API
# =============================================================================
# Run from the host machine (port 8000 is forwarded from the master VM)
#
# Usage:
#   ./scripts/submit_task.sh "Investigate high CPU usage"
#   ./scripts/submit_task.sh "Deploy security patch" high
# =============================================================================

TASK="${1:-Analyze and optimize system performance}"
PRIORITY="${2:-normal}"
API_URL="${SALT_API_URL:-http://localhost:8000}"

echo "Salt API: $API_URL"
echo "Task:     $TASK"
echo "Priority: $PRIORITY"
echo ""

# Step 1: Login and get a token
echo "--- Authenticating ---"
LOGIN_RESPONSE=$(curl -s -X POST "$API_URL/login" \
  -H 'Content-Type: application/json' \
  -d '{"username": "saltdev", "password": "saltdev", "eauth": "pam"}')

TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.return[0].token // empty')

if [ -z "$TOKEN" ]; then
    echo "ERROR: Authentication failed."
    echo "Response: $LOGIN_RESPONSE"
    echo ""
    echo "Make sure:"
    echo "  1. The master VM is running (vagrant up master)"
    echo "  2. salt-api service is running (vagrant ssh master -c 'sudo systemctl status salt-api')"
    echo "  3. Port 8000 is forwarded (check Vagrantfile)"
    exit 1
fi

echo "Token: ${TOKEN:0:20}..."
echo ""

# Step 2: Submit task via runner
echo "--- Submitting Task ---"
RESULT=$(curl -s -X POST "$API_URL" \
  -H "X-Auth-Token: $TOKEN" \
  -H 'Content-Type: application/json' \
  -d "{
    \"client\": \"runner\",
    \"fun\": \"agentic.submit_task\",
    \"task_description\": \"$TASK\",
    \"priority\": \"$PRIORITY\"
  }")

echo "$RESULT" | jq .
echo ""

# Step 3: Optionally run full orchestration
read -p "Run full orchestration for this task? (y/N) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "--- Running Orchestration ---"
    ORCH_RESULT=$(curl -s -X POST "$API_URL" \
      -H "X-Auth-Token: $TOKEN" \
      -H 'Content-Type: application/json' \
      -d "{
        \"client\": \"runner\",
        \"fun\": \"agentic.orchestrate\",
        \"task_description\": \"$TASK\"
      }")
    echo "$ORCH_RESULT" | jq .
fi

# Step 4: Query team status
echo ""
echo "--- Team Status ---"
STATUS=$(curl -s -X POST "$API_URL" \
  -H "X-Auth-Token: $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "client": "runner",
    "fun": "agentic.team_status"
  }')

echo "$STATUS" | jq '.return[0].summary // .return[0]'
