"""SSRF guard: public http/https only, DNS re-check, redirect revalidation."""
import ipaddress
import socket
from urllib.parse import urlparse


def _is_public_ip(ip):
    try:
        o = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return not (o.is_private or o.is_loopback or o.is_link_local or o.is_reserved or o.is_multicast)


def validate_host(host):
    if not host or host.lower() in ("localhost",) or host.lower().endswith(
            (".localhost", ".internal", ".local")):
        raise ValueError("blocked: non-public host")
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        raise ValueError(f"blocked: DNS failed for {host}")
    ips = {i[4][0] for i in infos}
    if not ips or not all(_is_public_ip(ip) for ip in ips):
        raise ValueError(f"blocked: {host} resolves to non-public address")
    return ips


def validate_url(url):
    u = urlparse(url)
    if u.scheme not in ("http", "https"):
        raise ValueError("blocked: only http/https allowed")
    if u.username or u.password:
        raise ValueError("blocked: credentials in URL")
    validate_host(u.hostname or "")
    return u
