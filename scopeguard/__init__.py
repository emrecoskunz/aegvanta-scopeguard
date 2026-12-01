"""Offline, deny-by-default IP scope policy evaluation."""
import json
from collections.abc import Mapping
from dataclasses import dataclass
from ipaddress import IPv4Network, IPv6Network, ip_address, ip_network
from typing import Iterable

__all__ = ['ScopePolicy', 'Decision']


@dataclass(frozen=True)
class Decision:
    permitted: bool
    reason: str


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate policy key')
        result[key] = value
    return result


def _parse_networks(values: Iterable[str]) -> tuple[IPv4Network | IPv6Network, ...]:
    if isinstance(values, (str, bytes, Mapping)):
        raise ValueError('Expected a collection of explicit CIDR strings')
    try:
        iterator = iter(values)
    except TypeError as exc:
        raise ValueError('Expected a collection of explicit CIDR strings') from exc
    networks = []
    for value in iterator:
        if not isinstance(value, str) or '/' not in value or '%' in value:
            raise ValueError('Expected an explicit, unscoped CIDR string')
        network = ip_network(value, strict=True)
        if isinstance(network, IPv6Network) and network.subnet_of(IPv6Network('::ffff:0:0/96')):
            raise ValueError('IPv4-mapped IPv6 networks are not supported')
        networks.append(network)
    return tuple(networks)


@dataclass(frozen=True, init=False)
class ScopePolicy:
    """Evaluate literal addresses against immutable allow and deny CIDRs.

    This is a policy helper, not an authorization or network enforcement mechanism.
    """
    allow: tuple[IPv4Network | IPv6Network, ...]
    deny: tuple[IPv4Network | IPv6Network, ...]

    def __init__(self, *, allow=(), deny=()):
        object.__setattr__(self, 'allow', _parse_networks(allow))
        object.__setattr__(self, 'deny', _parse_networks(deny))

    @classmethod
    def from_json(cls, text: str) -> 'ScopePolicy':
        """Parse an untrusted local JSON policy with an optional leading BOM.

        Raise ValueError for invalid input. Callers must stop on policy errors
        and must not substitute a permissive fallback.
        """
        if not isinstance(text, str):
            raise ValueError('Policy must be JSON text')
        try:
            data = json.loads(text.removeprefix('\ufeff'), object_pairs_hook=_unique_object)
        except RecursionError as exc:
            raise ValueError('Policy is nested too deeply') from exc
        if not isinstance(data, dict) or set(data) - {'allow', 'deny'}:
            raise ValueError('Policy must contain only allow/deny lists')
        if any(not isinstance(value, list) for value in data.values()):
            raise ValueError('Policy values must be lists')
        return cls(**data)

    def evaluate(self, target: str) -> Decision:
        if not isinstance(target, str) or '%' in target:
            return Decision(False, 'invalid_target')
        try:
            address = ip_address(target)
        except ValueError:
            return Decision(False, 'invalid_target')
        if getattr(address, 'ipv4_mapped', None) is not None:
            return Decision(False, 'invalid_target')
        if any(address.version == n.version and address in n for n in self.deny):
            return Decision(False, 'explicit_deny')
        if any(address.version == n.version and address in n for n in self.allow):
            return Decision(True, 'explicit_allow')
        return Decision(False, 'no_matching_allow')

    def permits(self, target: str) -> bool:
        return self.evaluate(target).permitted
