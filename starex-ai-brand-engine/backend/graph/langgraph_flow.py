from typing import Callable

class LangGraphFlow:
    """A lightweight LangGraph-style orchestrator for sequential AI workflow steps."""

    def __init__(self):
        self.steps = []

    def add_step(self, name: str, func: Callable[[dict], dict]):
        self.steps.append((name, func))
        return self

    def execute(self, context: dict) -> dict:
        for name, func in self.steps:
            context = func(context)
            if not isinstance(context, dict):
                raise ValueError(f"LangGraph node '{name}' returned invalid context")
        return context
