import yaml
from pathlib import Path
from typing import Dict, Any


def load_prompts() -> Dict[str, Any]:
    path = Path("config/prompts.yaml")
    if path.exists():
        with open(path) as f:
            return yaml.safe_load(f) or {}
    return {}


def get_system_prompt() -> str:
    prompts = load_prompts()
    return prompts.get("system_prompt", "")


def get_intervention_prompt_template() -> str:
    prompts = load_prompts()
    return prompts.get("intervention_prompt_template", "")


def get_few_shot_examples() -> list:
    prompts = load_prompts()
    return prompts.get("few_shot_examples", [])
