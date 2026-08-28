"""
Thin accessor so service code never queries PackingConfig directly.
Centralizing this means swapping to a cached lookup later touches one place.
"""
from packing.models import PackingConfig


def get_active_config() -> PackingConfig:
    return PackingConfig.get_active()
