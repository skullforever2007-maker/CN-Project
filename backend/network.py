import ipaddress
import logging

from fastapi import Request

from config import SERVER_IP, LAB_SUBNET_PREFIX, TRUSTED_PROXY_IP

log = logging.getLogger("uvicorn.error")


def get_client_ip(request: Request) -> str:
    """Return the real client IP.

    X-Real-IP is believed only when the direct peer is our trusted proxy.
    Otherwise anyone could fake the header.
    """
    peer = request.client.host if request.client else "unknown"
    header = request.headers.get("x-real-ip")
    log.info("client-ip: peer=%s x-real-ip=%s trusted-proxy=%s",
             peer, header, TRUSTED_PROXY_IP or "(none)")

    if TRUSTED_PROXY_IP and peer == TRUSTED_PROXY_IP and header:
        try:
            ipaddress.ip_address(header.strip())
            return header.strip()
        except ValueError:
            pass  # garbage header, fall back to the peer
    return peer


def in_lab(client_ip):
    if client_ip in ("127.0.0.1", SERVER_IP):
        return True
    try:
        net = ipaddress.ip_network(f"{SERVER_IP}/{LAB_SUBNET_PREFIX}", strict=False)
        return ipaddress.ip_address(client_ip) in net
    except ValueError:
        return False
