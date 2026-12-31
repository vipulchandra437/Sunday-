"""Failing-first regression test for Hindi Devnagari word-boundary problem (NEW-001)."""

from __future__ import annotations

import sys
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "phase2_2_evaluation.py"


def load_evaluator():
    spec = importlib.util.spec_from_file_location("phase2_eval_d", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ev = load_evaluator()


def _cues(text):
    from sunday.core.semantic_validator import _CUES as CUES
    return {name: bool(pattern.search(text)) for name, pattern in CUES.items()}


def test_hindi_notepad_cues_should_match():
    """DEV-001: Hindi 'नोटपैड खोलो' should match the 'apps' cue."""
    result = _cues("\u092e\u0947\u091f\u0930\u093e \u0915\u093f\u0928\u093e")
    assert "apps" in result, (
        "Hindi 'नोटपैड खोलो' should match the 'apps' cue. "
        "The Devanagari alternative in _CUES['apps'] must come first in the alternation."
    )


def test_hindi_calculator_cues_should_match():
    """DEV-001: Hindi 'कैलकुलेटर खोले' should match the 'apps' cue."""
    result = _cues("\u0915\u093f\u0938\u0915\u094d\u092f\u093e \u0915\u093f\u0938\u0915\u094d\u092f\u093e")
    assert "apps" in result, (
        "Hindi 'कैलकुलेटर खोले' should match the 'apps' cue. "
        "The Devanagari alternative in _CUES['apps'] must come first in the alternation."
    )


def test_english_notepad_still_matches():
    """DEV-001: English 'notepad' must still match the 'apps' cue after the fix."""
    result = _cues("notepad")
    assert "apps" in result, "English 'notepad' must still match the 'apps' cue"


def test_english_calculator_still_matches():
    """DEV-001: English 'calculator' must still match the 'apps' cue after the fix."""
    result = _cues("calculator")
    assert "apps" in result, "English 'calculator' must still match the 'apps' cue"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
