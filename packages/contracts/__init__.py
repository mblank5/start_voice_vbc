"""Top-level contracts package. Re-exports the stable public surface.

Downstream code should import from `packages.contracts` or explicit subpackages,
never from private internals.
"""

from packages.contracts._version import SCHEMA_VERSION

__all__ = ["SCHEMA_VERSION"]
