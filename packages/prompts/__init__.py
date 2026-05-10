"""Prompt management.

Source of truth = git (`templates/*.yaml`). Runtime serves resolved prompts via
`services/prompt-center`. CI runs `eval_runner.py` against every changed prompt.
"""

from packages.prompts.registry import PromptRegistry, load_default_registry
from packages.prompts.template import PromptEval, PromptTemplate

__all__ = ["PromptEval", "PromptRegistry", "PromptTemplate", "load_default_registry"]
