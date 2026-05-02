"""Shared pytest fixtures for ml-automation-azure."""

from __future__ import annotations

import pytest


@pytest.fixture
def mock_llm_response() -> dict:
    """Return a dict shaped like an LLM API response.

    Contains: id, model, choices with message.content, and usage stats.
    """
    return {
        "id": "chatcmpl-test-12345",
        "model": "claude-opus-4-7",
        "choices": [
            {
                "message": {
                    "content": "test response content"
                }
            }
        ],
        "usage": {
            "prompt_tokens": 10,
            "completion_tokens": 5,
            "total_tokens": 15
        }
    }


@pytest.fixture
def sample_dataset() -> list[dict]:
    """Return 10-row sample dataset for testing.

    Each row has id, feature_a, feature_b, and label.
    """
    return [
        {
            "id": i,
            "feature_a": float(i),
            "feature_b": float(i * 2),
            "label": i % 2
        }
        for i in range(10)
    ]


@pytest.fixture
def temp_workspace(tmp_path):
    """Return tmp_path as a canonical temp workspace.

    Thin wrapper for consistent naming across tests.
    """
    return tmp_path
