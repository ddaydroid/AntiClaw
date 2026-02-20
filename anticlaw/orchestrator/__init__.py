"""Orchestrator — stub for future multi-agent routing.

This module will coordinate multiple specialist agents in Level N,
routing tasks to the right agent and merging their results.

Planned responsibilities:
  - Decompose a user request into sub-tasks
  - Route sub-tasks to registered specialist agents
  - Merge and rank results
  - Handle inter-agent communication via the shared MemoryInterface

Currently: stub only. The package exists so `anticlaw.orchestrator`
can be imported and the architectural slot is clear.
"""
from __future__ import annotations
