"""策略工厂 — 批量策略注册与参数展开"""
from dataclasses import dataclass, field
from itertools import product
from typing import Any, Dict, List, Optional, Type
from strategies._base import BaseStrategy


@dataclass
class StrategyVariant:
    strategy_class: Type[BaseStrategy]
    params: Dict[str, Any]
    variant_name: str = ""
    enabled: bool = True

    def __post_init__(self):
        if not self.variant_name:
            parts = [f"{k}{v}" for k, v in sorted(self.params.items())]
            self.variant_name = f"{self.strategy_class.name}_{'_'.join(parts)}"


@dataclass
class StrategyFactory:
    _registry: Dict[str, Type[BaseStrategy]] = field(default_factory=dict)

    def register(self, sc: Type[BaseStrategy]) -> str:
        n = sc.name or sc.__name__
        self._registry[n] = sc
        return n

    def registered(self) -> List[str]:
        return list(self._registry.keys())

    def expand(self, grid: Dict[str, List[Any]], names: Optional[List[str]] = None) -> List[StrategyVariant]:
        ns = names or self.registered()
        results = []
        for name in ns:
            cls = self._registry.get(name)
            if cls is None:
                continue
            keys = list(grid.keys())
            vals = list(grid.values())
            for combo in product(*vals):
                results.append(StrategyVariant(strategy_class=cls, params=dict(zip(keys, combo))))
        return results

    def summary(self, variants: List[StrategyVariant]) -> str:
        lines = [f"StrategyFactory: {len(variants)} variants"]
        for v in variants:
            lines.append(f"  [{v.variant_name}] params={v.params}")
        return "\n".join(lines)
