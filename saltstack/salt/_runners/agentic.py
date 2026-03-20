"""
SaltStack Agentic AI - Custom Runner Module
=============================================

Runs on the Salt master to provide orchestration and coordination logic.
Execute via: salt-run agentic.<function> or through the Salt API.

Functions:
    agentic.orchestrate    - Full multi-agent pipeline
    agentic.team_status    - Consolidated agent overview
    agentic.submit_task    - Accept and queue a new task
    agentic.get_results    - Retrieve completed task results
    agentic.route_task     - Find best agent for a task
    agentic.log_result     - Persist workflow results
"""

import json
import logging
import os
import time
import uuid

import salt.client

log = logging.getLogger(__name__)

RESULTS_DIR = '/var/cache/salt/master/agentic'


def _ensure_results_dir():
    if not os.path.isdir(RESULTS_DIR):
        os.makedirs(RESULTS_DIR, exist_ok=True)


def _local_client():
    return salt.client.LocalClient()


def orchestrate(task_description):
    """
    Full 4-agent orchestration pipeline: research -> review -> action -> report.
    Returns a complete audit trail of the workflow.

    CLI Example::

        salt-run agentic.orchestrate "Investigate high CPU usage on web servers"
    """
    client = _local_client()
    workflow_id = str(uuid.uuid4())[:8]
    started = int(time.time())

    audit_trail = {
        'workflow_id': workflow_id,
        'task': task_description,
        'started': started,
        'phases': [],
    }

    log.info('agentic: starting orchestration %s for: %s', workflow_id, task_description)

    # Phase 1: Ping all agents
    log.info('agentic: phase 1 - ping all agents')
    ping_result = client.cmd('*', 'test.ping', timeout=10)
    audit_trail['phases'].append({
        'phase': 'connectivity_check',
        'result': ping_result,
        'timestamp': int(time.time()),
    })

    online_agents = [m for m, v in ping_result.items() if v is True]
    if not online_agents:
        audit_trail['error'] = 'No agents online'
        audit_trail['completed'] = int(time.time())
        _save_result(workflow_id, audit_trail)
        return audit_trail

    # Phase 2: Research agent thinks
    log.info('agentic: phase 2 - research agent thinks')
    think_result = client.cmd(
        'agent_role:research', 'agent.think',
        arg=[task_description],
        tgt_type='grain',
        timeout=30,
    )
    audit_trail['phases'].append({
        'phase': 'research_think',
        'agent_role': 'research',
        'result': think_result,
        'timestamp': int(time.time()),
    })

    # Phase 3: Research agent executes
    log.info('agentic: phase 3 - research agent executes')
    research_result = client.cmd(
        'agent_role:research', 'agent.execute',
        arg=[task_description],
        tgt_type='grain',
        timeout=30,
    )
    audit_trail['phases'].append({
        'phase': 'research_execute',
        'agent_role': 'research',
        'result': research_result,
        'timestamp': int(time.time()),
    })

    # Phase 4: Reviewer agent reviews research
    log.info('agentic: phase 4 - reviewer agent reviews')
    review_result = client.cmd(
        'agent_role:reviewer', 'agent.execute',
        arg=['Review research findings for: {}'.format(task_description)],
        kwarg={'plan': research_result},
        tgt_type='grain',
        timeout=30,
    )
    audit_trail['phases'].append({
        'phase': 'review_research',
        'agent_role': 'reviewer',
        'result': review_result,
        'timestamp': int(time.time()),
    })

    # Phase 5: Action agent thinks and executes
    log.info('agentic: phase 5 - action agent executes')
    action_result = client.cmd(
        'agent_role:action', 'agent.execute',
        arg=['Execute remediation for: {}'.format(task_description)],
        kwarg={'plan': research_result},
        tgt_type='grain',
        timeout=30,
    )
    audit_trail['phases'].append({
        'phase': 'action_execute',
        'agent_role': 'action',
        'result': action_result,
        'timestamp': int(time.time()),
    })

    # Phase 6: Reviewer validates action results
    log.info('agentic: phase 6 - reviewer validates action')
    validation_result = client.cmd(
        'agent_role:reviewer', 'agent.execute',
        arg=['Validate action results for: {}'.format(task_description)],
        kwarg={'plan': action_result},
        tgt_type='grain',
        timeout=30,
    )
    audit_trail['phases'].append({
        'phase': 'validate_action',
        'agent_role': 'reviewer',
        'result': validation_result,
        'timestamp': int(time.time()),
    })

    # Phase 7: Reporter generates final report
    log.info('agentic: phase 7 - reporter generates report')
    report_result = client.cmd(
        'agent_role:reporter', 'agent.execute',
        arg=['Generate report for: {}'.format(task_description)],
        kwarg={'plan': {
            'research': research_result,
            'review': review_result,
            'action': action_result,
            'validation': validation_result,
        }},
        tgt_type='grain',
        timeout=30,
    )
    audit_trail['phases'].append({
        'phase': 'generate_report',
        'agent_role': 'reporter',
        'result': report_result,
        'timestamp': int(time.time()),
    })

    # Phase 8: Final status from all agents
    log.info('agentic: phase 8 - final status')
    final_status = client.cmd('*', 'agent.status', timeout=10)
    audit_trail['phases'].append({
        'phase': 'final_status',
        'result': final_status,
        'timestamp': int(time.time()),
    })

    audit_trail['completed'] = int(time.time())
    audit_trail['duration_seconds'] = audit_trail['completed'] - started
    audit_trail['success'] = True

    _save_result(workflow_id, audit_trail)
    log.info('agentic: orchestration %s completed in %ds', workflow_id, audit_trail['duration_seconds'])

    return audit_trail


def team_status():
    """
    Consolidated view of all agents: who is idle, busy, their roles.

    CLI Example::

        salt-run agentic.team_status
    """
    client = _local_client()
    status_data = client.cmd('*', 'agent.status', timeout=10)
    capabilities_data = client.cmd('*', 'agent.capabilities', timeout=10)

    agents = {}
    for minion_id in set(list(status_data.keys()) + list(capabilities_data.keys())):
        agents[minion_id] = {
            'status': status_data.get(minion_id, {}),
            'capabilities': capabilities_data.get(minion_id, {}),
        }

    summary = {
        'total_agents': len(agents),
        'online': list(agents.keys()),
        'idle': [m for m, d in agents.items()
                 if isinstance(d.get('status'), dict) and d['status'].get('status') == 'idle'],
        'busy': [m for m, d in agents.items()
                 if isinstance(d.get('status'), dict) and d['status'].get('status') == 'busy'],
    }

    return {
        'summary': summary,
        'agents': agents,
        'timestamp': int(time.time()),
    }


def submit_task(task_description, priority='normal'):
    """
    Accept a new task, fire an agent/new_task event, return a task ID.

    CLI Example::

        salt-run agentic.submit_task "Investigate memory leak" priority=high
    """
    task_id = str(uuid.uuid4())[:8]

    event_data = {
        'task_id': task_id,
        'task': task_description,
        'priority': priority,
        'submitted': int(time.time()),
    }

    # Fire event for reactor to pick up
    caller = salt.client.Caller()
    caller.cmd('event.fire_master', event_data, 'agent/new_task')

    _ensure_results_dir()
    task_file = os.path.join(RESULTS_DIR, 'task_{}.json'.format(task_id))
    with open(task_file, 'w') as fh:
        json.dump(event_data, fh, indent=2)

    log.info('agentic: task %s submitted: %s (priority: %s)', task_id, task_description, priority)

    return {
        'task_id': task_id,
        'status': 'submitted',
        'task': task_description,
        'priority': priority,
    }


def get_results(task_id=None):
    """
    Return results from completed workflows.

    CLI Example::

        salt-run agentic.get_results
        salt-run agentic.get_results task_id=abc12345
    """
    _ensure_results_dir()

    if task_id:
        result_file = os.path.join(RESULTS_DIR, 'workflow_{}.json'.format(task_id))
        if os.path.exists(result_file):
            with open(result_file, 'r') as fh:
                return json.load(fh)
        return {'error': 'No results found for task_id: {}'.format(task_id)}

    results = []
    for fname in sorted(os.listdir(RESULTS_DIR), reverse=True):
        if fname.startswith('workflow_') and fname.endswith('.json'):
            fpath = os.path.join(RESULTS_DIR, fname)
            try:
                with open(fpath, 'r') as fh:
                    results.append(json.load(fh))
            except (json.JSONDecodeError, IOError):
                continue
    return results if results else {'message': 'No completed workflows found.'}


def route_task(task, capabilities_required=None):
    """
    Find the best agent for a task based on required capabilities.

    CLI Example::

        salt-run agentic.route_task "Deploy fix" capabilities_required='["execute", "deploy"]'
    """
    if capabilities_required is None:
        capabilities_required = []

    client = _local_client()
    all_caps = client.cmd('*', 'agent.capabilities', timeout=10)

    best_match = None
    best_score = -1

    for minion_id, caps in all_caps.items():
        if not isinstance(caps, dict):
            continue
        agent_caps = caps.get('capabilities', [])
        score = len(set(capabilities_required) & set(agent_caps))
        if score > best_score:
            best_score = score
            best_match = minion_id

    if best_match:
        return {
            'routed_to': best_match,
            'task': task,
            'match_score': best_score,
            'total_required': len(capabilities_required),
        }

    return {'error': 'No agent found matching capabilities: {}'.format(capabilities_required)}


def log_result(task_id, result):
    """
    Persist a workflow result to disk.

    CLI Example::

        salt-run agentic.log_result task_id=abc123 result='{"status": "done"}'
    """
    _ensure_results_dir()
    result_file = os.path.join(RESULTS_DIR, 'workflow_{}.json'.format(task_id))
    data = {
        'task_id': task_id,
        'result': result,
        'logged_at': int(time.time()),
    }
    with open(result_file, 'w') as fh:
        json.dump(data, fh, indent=2)
    log.info('agentic: result logged for task %s', task_id)
    return {'logged': True, 'task_id': task_id}


def _save_result(workflow_id, data):
    """Internal: save workflow result."""
    _ensure_results_dir()
    result_file = os.path.join(RESULTS_DIR, 'workflow_{}.json'.format(workflow_id))
    with open(result_file, 'w') as fh:
        json.dump(data, fh, indent=2, default=str)
