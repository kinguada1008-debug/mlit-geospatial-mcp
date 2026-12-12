"""Fail-closed offline test isolation for mlit-geospatial-mcp."""

from __future__ import annotations

from collections.abc import Iterator
import ipaddress
import os
import socket
import tempfile

try:
    import pytest  # type: ignore[import-not-found]
except ImportError:
    pytest = None  # type: ignore[assignment]

_LOOPBACK_HOSTS = {"", "localhost"}
_ORIG_SOCKET_CONNECT = socket.socket.connect
_ORIG_SOCKET_CONNECT_EX = socket.socket.connect_ex
_ORIG_CREATE_CONNECTION = socket.create_connection
_CLOUDSDK_TMP_DIR: tempfile.TemporaryDirectory[str] | None = None
_GUARD_INSTALLED = False


def _is_loopback_host(host: object) -> bool:
    if host is None:
        return True
    s = str(host).strip().lower().split("%", 1)[0]
    if s in _LOOPBACK_HOSTS:
        return True
    try:
        ip = ipaddress.ip_address(s)
    except ValueError:
        return False
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped
    return ip.is_loopback or ip.is_unspecified


def _install_guards() -> None:
    global _CLOUDSDK_TMP_DIR, _GUARD_INSTALLED
    if _GUARD_INSTALLED:
        return
    _GUARD_INSTALLED = True

    _CLOUDSDK_TMP_DIR = tempfile.TemporaryDirectory(prefix="sorai_mlit_test_gcloud_")
    os.environ["CLOUDSDK_CONFIG"] = _CLOUDSDK_TMP_DIR.name
    for key in ("MLIT_API_KEY", "LIBRARY_API_KEY", "GOOGLE_APPLICATION_CREDENTIALS"):
        os.environ[key] = ""

    def _guarded_connect(self: socket.socket, address: object) -> None:
        if getattr(self, "family", None) == getattr(socket, "AF_UNIX", None):
            return _ORIG_SOCKET_CONNECT(self, address)
        host = address[0] if isinstance(address, tuple) and address else address
        if not _is_loopback_host(host):
            raise RuntimeError(f"[Fail-Closed Test Guard] Outbound network blocked in mlit tests: {address!r}")
        return _ORIG_SOCKET_CONNECT(self, address)

    def _guarded_connect_ex(self: socket.socket, address: object) -> int:
        if getattr(self, "family", None) == getattr(socket, "AF_UNIX", None):
            return _ORIG_SOCKET_CONNECT_EX(self, address)
        host = address[0] if isinstance(address, tuple) and address else address
        if not _is_loopback_host(host):
            raise RuntimeError(f"[Fail-Closed Test Guard] Outbound network blocked in mlit tests: {address!r}")
        return _ORIG_SOCKET_CONNECT_EX(self, address)

    def _guarded_create_connection(address: tuple[str | None, int], *args: object, **kwargs: object) -> socket.socket:
        host = address[0] if isinstance(address, tuple) and address else None
        if not _is_loopback_host(host):
            raise RuntimeError(f"[Fail-Closed Test Guard] Outbound network blocked in mlit tests: {address!r}")
        return _ORIG_CREATE_CONNECTION(address, *args, **kwargs)

    socket.socket.connect = _guarded_connect  # type: ignore[method-assign]
    socket.socket.connect_ex = _guarded_connect_ex  # type: ignore[method-assign]
    socket.create_connection = _guarded_create_connection  # type: ignore[assignment]


def pytest_configure(config: object) -> None:
    _ = config
    _install_guards()


def pytest_unconfigure(config: object) -> None:
    _ = config
    if _CLOUDSDK_TMP_DIR is not None:
        _CLOUDSDK_TMP_DIR.cleanup()


if pytest is not None:

    @pytest.fixture(scope="session", autouse=True)
    def _fail_closed_mlit_isolation() -> Iterator[None]:
        _install_guards()
        yield
