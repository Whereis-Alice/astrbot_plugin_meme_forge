"""Compatibility helpers for the plugin's grouped AstrBot configuration."""

from __future__ import annotations

from collections.abc import MutableMapping
from typing import Any

CONFIG_GROUPS: dict[str, str] = {
    "require_wake": "interaction",
    "trigger_prefix": "interaction",
    "fuzzy_match": "interaction",
    "keyword_aliases": "interaction",
    "generation_timeout": "generation",
    "max_parallel_generations": "generation",
    "compress_output": "generation",
    "max_output_size": "generation",
    "transparent_output_as_gif": "generation",
    "max_input_image_mb": "generation",
    "allow_private_image_urls": "generation",
    "avatar_cache_size": "generation",
    "disabled_memes": "collections",
    "max_favorites": "collections",
    "history_limit": "collections",
    "grabber_enabled": "grabber",
    "grabber_send_mode": "grabber",
    "grabber_max_files": "grabber",
    "grabber_retention_minutes": "grabber",
    "grabber_list_mode": "grabber",
    "grabber_group_list": "grabber",
    "maker_enabled": "maker",
    "pjsk_enabled": "pjsk",
    "pjsk_download_timeout": "pjsk",
    "pjsk_output_scale": "pjsk",
    "check_resources_on_start": "resources",
    "resource_check_timeout": "resources",
    "extension_download_timeout": "resources",
    "gouqi_extension_enabled": "resources",
    "gouqi_download_timeout": "resources",
    "dashboard_preview_max_mb": "dashboard",
}


def get_config_value(config: Any, key: str, default: Any) -> Any:
    """Read grouped settings while still accepting a flat mapping."""
    group_name = CONFIG_GROUPS.get(key)
    try:
        if group_name is not None:
            group = config.get(group_name)
            if isinstance(group, MutableMapping) and key in group:
                return group[key]
        return config.get(key, default)
    except AttributeError:
        try:
            return config[key]
        except (KeyError, TypeError):
            return default


def set_config_value(config: Any, key: str, value: Any) -> None:
    """Update the existing group so AstrBot persists the same schema shape."""
    group_name = CONFIG_GROUPS.get(key)
    group = config.get(group_name) if group_name is not None else None
    if isinstance(group, MutableMapping):
        group[key] = value
    else:
        config[key] = value
