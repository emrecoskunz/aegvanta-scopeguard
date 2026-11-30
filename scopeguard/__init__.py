"""Offline, deny-by-default IP scope policy evaluation."""
from dataclasses import dataclass
from ipaddress import IPv4Network, IPv6Network, ip_address, ip_network
from typing import Iterable

__all__ = ['ScopePolicy', 'Decision']


@dataclass(frozen=True)
class Decision:
    permitted: bool
    reason: str


def _parse_networks(values: Iterable[str]) -> tuple[IPv4Network | IPv6Network, ...]:
    if isinstance(values, (str, bytes)):
        raise ValueError('Expected a collection of explicit CIDR strings')
    networks = []
    for value in values:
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
