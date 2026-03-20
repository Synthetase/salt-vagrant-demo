"""
Custom grains module for agent identity.
Augments static grains with dynamic agent metadata.
"""

import time


def agent_identity():
    grains = {
        'agent_version': '0.1.0',
        'agent_framework': 'saltstack-agentic',
        'agent_started': int(time.time()),
    }
    return grains
