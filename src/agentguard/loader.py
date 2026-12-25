"""Bounded JSON/YAML loading without executing fixture content."""

import hashlib
import json
import threading
from collections import OrderedDict
from pathlib import Path
from typing import TYPE_CHECKING, Any

import yaml

from agentguard.contracts import MAX_BYTES, MAX_DEPTH, Suite, validate_json

if TYPE_CHECKING:
    from agentguard.evaluators.registry import Registry


class ConfigError(ValueError):
    """A safe configuration error containing no fixture or parser details."""


_SUITE_CACHE_MAX_BYTES = 1024 * 1024
_SUITE_CACHE_MAX_ENTRIES = 16
_SUITE_CACHE: OrderedDict[tuple[str, str], tuple[Suite, int]] = OrderedDict()
_SUITE_CACHE_BYTES = 0
_SUITE_CACHE_LOCK = threading.Lock()


class _SafeLoader(yaml.SafeLoader):
    def compose_node(self, parent: Any, index: Any) -> Any:
        if self.check_event(yaml.AliasEvent):
            raise ConfigError("YAML aliases are not allowed")
        self._depth = getattr(self, "_depth", -1) + 1
        if self._depth > MAX_DEPTH:
            raise ConfigError("Configuration nesting exceeds limit")
        try:
            return super().compose_node(parent, index)
        finally:
            self._depth -= 1

    def construct_mapping(self, node: Any, deep: bool = False) -> dict[str, Any]:
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if type(key) is not str or key in result:
                raise ConfigError("Invalid or duplicate mapping key")
            result[key] = self.construct_object(value_node, deep=deep)
        return result


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ConfigError("Duplicate mapping key")
        result[key] = value
    return result


def _constant(_: str) -> Any:
    raise ConfigError("Non-finite JSON number")


def _parse_suite(data: bytes, suffix: str) -> Suite:
    text = data.decode("utf-8")
    if suffix == ".json":
        payload = json.loads(text, object_pairs_hook=_pairs, parse_constant=_constant)
    elif suffix in (".yaml", ".yml"):
        payload = yaml.load(text, Loader=_SafeLoader)
    else:
        raise ConfigError("Suite must be JSON or YAML")
    validate_json(payload)
    return Suite.model_validate(payload)


def _clear_suite_cache() -> None:
    """Clear the bounded in-memory parsed-suite cache."""
    global _SUITE_CACHE_BYTES
    with _SUITE_CACHE_LOCK:
        _SUITE_CACHE.clear()
        _SUITE_CACHE_BYTES = 0


def _load_parsed_suite(data: bytes, suffix: str, use_cache: bool) -> Suite:
    global _SUITE_CACHE_BYTES
    key = (suffix, hashlib.sha256(data).hexdigest())
    if use_cache:
        with _SUITE_CACHE_LOCK:
            cached = _SUITE_CACHE.get(key)
            if cached is not None:
                _SUITE_CACHE.move_to_end(key)
                return cached[0].model_copy(deep=True)

    suite = _parse_suite(data, suffix)
    if use_cache and len(data) <= _SUITE_CACHE_MAX_BYTES:
        with _SUITE_CACHE_LOCK:
            previous = _SUITE_CACHE.pop(key, None)
            if previous is not None:
                _SUITE_CACHE_BYTES -= previous[1]
            _SUITE_CACHE[key] = (suite.model_copy(deep=True), len(data))
            _SUITE_CACHE_BYTES += len(data)
            while (
                len(_SUITE_CACHE) > _SUITE_CACHE_MAX_ENTRIES
                or _SUITE_CACHE_BYTES > _SUITE_CACHE_MAX_BYTES
            ):
                _, (_, removed_size) = _SUITE_CACHE.popitem(last=False)
                _SUITE_CACHE_BYTES -= removed_size
    return suite


def load_suite(
    path: str | Path,
    registry: "Registry | None" = None,
    *,
    use_cache: bool = True,
) -> Suite:
    """Load and validate a suite, including check parameters, before execution."""
    try:
        source = Path(path)
        with source.open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ConfigError("Configuration exceeds size limit")
        suite = _load_parsed_suite(data, source.suffix.lower(), use_cache)
        if registry is None:
            from agentguard.evaluators.registry import default_registry

            registry = default_registry()
        for case in suite.cases:
            for check in case.checks:
                registry.validate(check)
        return suite
    except Exception:
        raise ConfigError("Invalid suite configuration or unreadable file") from None
