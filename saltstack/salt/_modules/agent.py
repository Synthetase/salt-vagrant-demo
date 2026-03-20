"""
SaltStack Agentic AI - Custom Execution Module
================================================

This module provides agent capabilities for Salt minions acting as AI agents.
Each minion uses its grains (agent_role, capabilities) and pillar data to
determine its behavior.

By default, agent.think() and agent.execute() simulate AI reasoning with
Python logic. Set pillar agent:llm:enabled to true with a valid API key
to use real LLM calls via the Anthropic API.

Functions:
    agent.status       - Current agent state (idle/busy/error)
    agent.capabilities - Agent role and capability listing
    agent.think        - Reason about a task (simulated or LLM)
    agent.execute      - Execute a task based on role
    agent.delegate     - Send a task to another agent
    agent.respond      - Send a message on the event bus
    agent.get_team_status - Query mine for all agents
    agent.request_help - Fire a help_needed event
"""

import json
import logging
import os
import time
import uuid

log = logging.getLogger(__name__)

STATE_FILE = '/var/cache/salt/agent_state.json'


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _read_state():
    """Read persisted agent state from disk."""
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, 'r') as fh:
                return json.load(fh)
        except (json.JSONDecodeError, IOError):
            pass
    return {
        'status': 'idle',
        'current_task': None,
        'last_completed_task': None,
        'last_updated': int(time.time()),
        'tasks_completed': 0,
    }


def _write_state(state):
    """Persist agent state to disk."""
    state['last_updated'] = int(time.time())
    state_dir = os.path.dirname(STATE_FILE)
    if not os.path.isdir(state_dir):
        os.makedirs(state_dir, exist_ok=True)
    with open(STATE_FILE, 'w') as fh:
        json.dump(state, fh, indent=2)


def _get_role():
    """Get agent role from grains."""
    return __grains__.get('agent_role', 'unknown')


def _get_llm_config():
    """Get LLM configuration from pillar."""
    return __pillar__.get('agent', {}).get('llm', {})


def _get_role_config():
    """Get role-specific configuration from pillar."""
    return __pillar__.get('agent', {}).get('role_config', {})


def _get_thinking_time():
    """Get simulated thinking time from pillar."""
    return __pillar__.get('agent', {}).get('thinking_time_seconds', 2)


def _llm_call(prompt, system_context):
    """
    Call an LLM if enabled in pillar, otherwise return None.
    Requires the `anthropic` Python package to be installed on the minion.
    """
    cfg = _get_llm_config()
    if not cfg.get('enabled', False):
        return None

    api_key = cfg.get('api_key', '')
    if not api_key:
        log.warning('agent: LLM enabled but no api_key configured in pillar')
        return None

    try:
        import anthropic  # noqa: delayed import
        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model=cfg.get('model', 'claude-sonnet-4-6'),
            max_tokens=cfg.get('max_tokens', 1024),
            temperature=cfg.get('temperature', 0.7),
            system=system_context,
            messages=[{'role': 'user', 'content': prompt}],
        )
        return response.content[0].text
    except ImportError:
        log.error('agent: anthropic package not installed; falling back to simulation')
        return None
    except Exception as exc:
        log.error('agent: LLM call failed: %s', exc)
        return None


# ---------------------------------------------------------------------------
# Simulated thinking per role
# ---------------------------------------------------------------------------

def _simulate_think_research(task, context):
    return {
        'thought_process': [
            'Analyzing task requirements: {}'.format(task),
            'Identifying relevant information sources',
            'Planning search strategy across {} domains'.format(
                len(_get_role_config().get('allowed_domains', ['internal']))
            ),
            'Preparing extraction and summarization pipeline',
        ],
        'conclusion': 'Research plan formulated. Will search {} sources with depth {}.'.format(
            _get_role_config().get('max_sources', 5),
            _get_role_config().get('search_depth', 3),
        ),
        'next_steps': [
            'Execute broad search across allowed domains',
            'Filter and rank results by relevance',
            'Extract key findings',
            'Produce structured summary',
        ],
    }


def _simulate_think_action(task, context):
    return {
        'thought_process': [
            'Evaluating task for execution: {}'.format(task),
            'Checking execution mode: {}'.format(_get_role_config().get('execution_mode', 'safe')),
            'Validating against allowed actions',
            'Planning rollback strategy' if _get_role_config().get('rollback_enabled') else 'No rollback configured',
        ],
        'conclusion': 'Action plan ready. Execution mode: {}, validation: {}.'.format(
            _get_role_config().get('execution_mode', 'safe'),
            'required' if _get_role_config().get('validation_required') else 'optional',
        ),
        'next_steps': [
            'Validate prerequisites',
            'Execute primary action',
            'Verify results',
            'Report outcome',
        ],
    }


def _simulate_think_reviewer(task, context):
    criteria = _get_role_config().get('review_criteria', ['accuracy', 'completeness'])
    return {
        'thought_process': [
            'Reviewing submission: {}'.format(task),
            'Applying review criteria: {}'.format(', '.join(criteria)),
            'Checking against approval threshold: {}'.format(
                _get_role_config().get('approval_threshold', 0.8)
            ),
        ],
        'conclusion': 'Review framework prepared. Will evaluate against {} criteria.'.format(len(criteria)),
        'next_steps': [
            'Score each criterion',
            'Calculate overall quality score',
            'Determine approval or rejection',
            'Provide actionable feedback',
        ],
    }


def _simulate_think_reporter(task, context):
    formats = _get_role_config().get('output_formats', ['summary'])
    return {
        'thought_process': [
            'Preparing report for: {}'.format(task),
            'Available output formats: {}'.format(', '.join(formats)),
            'Metrics inclusion: {}'.format(_get_role_config().get('include_metrics', True)),
            'Timeline inclusion: {}'.format(_get_role_config().get('include_timeline', True)),
        ],
        'conclusion': 'Report structure defined. Will produce {} format(s).'.format(len(formats)),
        'next_steps': [
            'Gather all workflow data',
            'Format findings',
            'Generate report',
            'Distribute via notification channels',
        ],
    }


_THINK_DISPATCH = {
    'research': _simulate_think_research,
    'action': _simulate_think_action,
    'reviewer': _simulate_think_reviewer,
    'reporter': _simulate_think_reporter,
}


# ---------------------------------------------------------------------------
# Simulated execution per role
# ---------------------------------------------------------------------------

def _simulate_execute_research(task, plan):
    return {
        'findings': [
            {'source': 'internal_docs', 'relevance': 0.92, 'summary': 'Found 3 relevant documents on: {}'.format(task)},
            {'source': 'database', 'relevance': 0.85, 'summary': 'Historical data shows patterns related to the task'},
            {'source': 'external_web', 'relevance': 0.78, 'summary': 'Industry best practices identified'},
        ],
        'summary': 'Research complete for "{}". Analyzed {} sources, extracted key findings.'.format(
            task, _get_role_config().get('max_sources', 5)
        ),
        'confidence': 0.88,
        'recommendations': [
            'Proceed with action based on findings',
            'Consider additional review for high-impact changes',
        ],
    }


def _simulate_execute_action(task, plan):
    return {
        'actions_taken': [
            {'action': 'validate_prerequisites', 'status': 'passed', 'duration_ms': 150},
            {'action': 'execute_primary', 'status': 'completed', 'duration_ms': 1200},
            {'action': 'verify_results', 'status': 'passed', 'duration_ms': 300},
        ],
        'summary': 'Action completed for "{}". All steps passed validation.'.format(task),
        'success': True,
        'rollback_available': _get_role_config().get('rollback_enabled', True),
    }


def _simulate_execute_reviewer(task, plan):
    criteria = _get_role_config().get('review_criteria', ['accuracy', 'completeness', 'safety'])
    scores = {c: round(0.75 + (hash(c + task) % 25) / 100.0, 2) for c in criteria}
    avg_score = sum(scores.values()) / len(scores) if scores else 0
    threshold = _get_role_config().get('approval_threshold', 0.8)
    return {
        'scores': scores,
        'overall_score': round(avg_score, 2),
        'threshold': threshold,
        'approved': avg_score >= threshold,
        'feedback': 'Quality meets standards.' if avg_score >= threshold else 'Needs improvement in some criteria.',
        'summary': 'Review complete for "{}". Score: {:.2f}/{:.2f}.'.format(task, avg_score, threshold),
    }


def _simulate_execute_reporter(task, plan):
    return {
        'report': {
            'title': 'Workflow Report: {}'.format(task),
            'timestamp': int(time.time()),
            'sections': [
                {'heading': 'Overview', 'content': 'Task "{}" processed through full pipeline.'.format(task)},
                {'heading': 'Research Findings', 'content': 'Multiple sources analyzed with high confidence.'},
                {'heading': 'Actions Taken', 'content': 'All planned actions executed successfully.'},
                {'heading': 'Quality Review', 'content': 'Passed quality gates within acceptable thresholds.'},
            ],
            'metrics': {
                'total_pipeline_steps': 4,
                'agents_involved': 4,
                'overall_success': True,
            },
        },
        'summary': 'Report generated for "{}". Distributed to {} channels.'.format(
            task, len(_get_role_config().get('notification_channels', ['log']))
        ),
        'distributed': True,
    }


_EXECUTE_DISPATCH = {
    'research': _simulate_execute_research,
    'action': _simulate_execute_action,
    'reviewer': _simulate_execute_reviewer,
    'reporter': _simulate_execute_reporter,
}


# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------

def status():
    """
    Return current agent status.

    CLI Example::

        salt '*' agent.status
    """
    state = _read_state()
    state['agent_role'] = _get_role()
    state['minion_id'] = __grains__.get('id', 'unknown')
    return state


def capabilities():
    """
    Return agent role and capabilities from grains.

    CLI Example::

        salt '*' agent.capabilities
    """
    return {
        'minion_id': __grains__.get('id', 'unknown'),
        'agent_role': _get_role(),
        'capabilities': __grains__.get('capabilities', []),
        'specialization': __grains__.get('specialization', 'none'),
        'agent_team': __grains__.get('agent_team', 'unassigned'),
        'agent_version': __grains__.get('agent_version', 'unknown'),
        'agent_framework': __grains__.get('agent_framework', 'unknown'),
        'llm_enabled': _get_llm_config().get('enabled', False),
    }


def think(task, context=None):
    """
    Reason about a task. Uses LLM if enabled, otherwise simulates.

    CLI Example::

        salt 'minion1' agent.think "Investigate high CPU usage"
        salt 'minion1' agent.think "Analyze logs" context='{"timeframe": "24h"}'
    """
    role = _get_role()
    task_id = str(uuid.uuid4())[:8]

    # Update state to busy
    state = _read_state()
    state['status'] = 'busy'
    state['current_task'] = {'id': task_id, 'task': task, 'phase': 'thinking'}
    _write_state(state)

    # Try LLM first
    role_config = _get_role_config()
    system_prompt = role_config.get('system_prompt', 'You are a {} agent.'.format(role))
    prompt = 'Task: {}\nContext: {}\n\nAnalyze this task and provide your thought process, conclusion, and next steps as JSON.'.format(
        task, json.dumps(context) if context else 'None provided'
    )

    llm_response = _llm_call(prompt, system_prompt)

    if llm_response is not None:
        try:
            result = json.loads(llm_response)
        except json.JSONDecodeError:
            result = {
                'thought_process': [llm_response],
                'conclusion': 'LLM analysis complete.',
                'next_steps': ['Review LLM output and proceed.'],
            }
        result['source'] = 'llm'
    else:
        # Simulate thinking
        time.sleep(_get_thinking_time())
        simulate_fn = _THINK_DISPATCH.get(role)
        if simulate_fn:
            result = simulate_fn(task, context)
        else:
            result = {
                'thought_process': ['Unknown role: {}'.format(role)],
                'conclusion': 'Cannot determine thinking strategy for role.',
                'next_steps': ['Request role assignment.'],
            }
        result['source'] = 'simulation'

    result['task_id'] = task_id
    result['agent_role'] = role
    result['minion_id'] = __grains__.get('id', 'unknown')
    result['timestamp'] = int(time.time())

    # Update state back to idle
    state['status'] = 'idle'
    state['current_task'] = None
    _write_state(state)

    return result


def execute(task, plan=None):
    """
    Execute a task based on the agent's role.
    Fires an agent/task_complete event on completion.

    CLI Example::

        salt 'minion1' agent.execute "Search for CPU usage patterns"
        salt 'minion2' agent.execute "Deploy fix" plan='{"action": "restart_service"}'
    """
    role = _get_role()
    task_id = str(uuid.uuid4())[:8]

    # Update state to busy
    state = _read_state()
    state['status'] = 'busy'
    state['current_task'] = {'id': task_id, 'task': task, 'phase': 'executing'}
    _write_state(state)

    # Try LLM first
    role_config = _get_role_config()
    system_prompt = role_config.get('system_prompt', 'You are a {} agent.'.format(role))
    prompt = 'Task: {}\nPlan: {}\n\nExecute this task and provide results as JSON with a summary field.'.format(
        task, json.dumps(plan) if plan else 'No plan provided'
    )

    llm_response = _llm_call(prompt, system_prompt)

    if llm_response is not None:
        try:
            result = json.loads(llm_response)
        except json.JSONDecodeError:
            result = {'output': llm_response, 'summary': 'LLM execution complete.'}
        result['source'] = 'llm'
    else:
        # Simulate execution
        time.sleep(_get_thinking_time())
        execute_fn = _EXECUTE_DISPATCH.get(role)
        if execute_fn:
            result = execute_fn(task, plan)
        else:
            result = {'summary': 'No execution logic for role: {}'.format(role), 'success': False}
        result['source'] = 'simulation'

    result['task_id'] = task_id
    result['agent_role'] = role
    result['minion_id'] = __grains__.get('id', 'unknown')
    result['timestamp'] = int(time.time())

    # Save result to disk
    result_dir = __pillar__.get('agent', {}).get('result_dir', '/srv/agent/results')
    if not os.path.isdir(result_dir):
        os.makedirs(result_dir, exist_ok=True)
    result_file = os.path.join(result_dir, '{}.json'.format(task_id))
    with open(result_file, 'w') as fh:
        json.dump(result, fh, indent=2)

    # Fire task_complete event
    event_data = {
        'task_id': task_id,
        'task': task,
        'agent_role': role,
        'minion_id': __grains__.get('id', 'unknown'),
        'result': result,
        'success': result.get('success', True),
    }
    __salt__['event.fire_master'](event_data, 'agent/task_complete')

    # Update state
    state['status'] = 'idle'
    state['current_task'] = None
    state['last_completed_task'] = {'id': task_id, 'task': task, 'timestamp': int(time.time())}
    state['tasks_completed'] = state.get('tasks_completed', 0) + 1
    _write_state(state)

    return result


def delegate(target_minion, task, context=None):
    """
    Delegate a task to another agent via publish.

    CLI Example::

        salt 'minion1' agent.delegate minion2 "Deploy the fix"
    """
    log.info('agent: delegating task to %s: %s', target_minion, task)

    result = __salt__['publish.publish'](
        target_minion,
        'agent.think',
        arg=[task],
    )

    return {
        'delegated_to': target_minion,
        'task': task,
        'delegation_result': result,
        'delegated_by': __grains__.get('id', 'unknown'),
        'timestamp': int(time.time()),
    }


def respond(message, target=None):
    """
    Send a message on the event bus.

    CLI Example::

        salt 'minion1' agent.respond "Research complete, findings attached"
        salt 'minion1' agent.respond "Need help with analysis" target=minion3
    """
    event_data = {
        'message': message,
        'from': __grains__.get('id', 'unknown'),
        'from_role': _get_role(),
        'target': target or 'broadcast',
        'timestamp': int(time.time()),
    }
    __salt__['event.fire_master'](event_data, 'agent/message')
    return event_data


def get_team_status():
    """
    Query the mine for status of all agents in the team.

    CLI Example::

        salt 'minion1' agent.get_team_status
    """
    mine_data = __salt__['mine.get']('*', 'agent.status')
    team = __grains__.get('agent_team', 'unknown')
    return {
        'team': team,
        'queried_by': __grains__.get('id', 'unknown'),
        'agents': mine_data,
        'timestamp': int(time.time()),
    }


def request_help(problem_description):
    """
    Fire a help_needed event for the reactor to route.

    CLI Example::

        salt 'minion1' agent.request_help "Cannot access external API"
    """
    event_data = {
        'problem': problem_description,
        'from': __grains__.get('id', 'unknown'),
        'from_role': _get_role(),
        'capabilities_needed': [],
        'timestamp': int(time.time()),
    }
    __salt__['event.fire_master'](event_data, 'agent/help_needed')
    return {'help_requested': True, 'event_data': event_data}
