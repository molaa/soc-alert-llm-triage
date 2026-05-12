import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.triage import TriageResult, build_prompt, load_prompt_template


def test_build_prompt_substitutes_alert_json():
    prompt = build_prompt({"foo": "bar"})
    assert '"foo": "bar"' in prompt
    assert "{alert_json}" not in prompt


def test_triage_result_validates_criticity():
    with pytest.raises(ValidationError):
        TriageResult(
            alert_id="x",
            estimated_criticity="invalid",
            likely_scenario="test scenario",
            key_observables=["a", "b", "c"],
            questions_for_l2=["q1", "q2", "q3"],
            confidence="low",
            model_used="test-model",
            elapsed_seconds=0.0,
        )


def test_load_prompt_template_not_empty():
    template = load_prompt_template()
    assert template.strip()
    assert "{alert_json}" in template
