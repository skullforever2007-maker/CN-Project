import ipaddress
from config import SERVER_IP, LAB_SUBNET_PREFIX


def in_lab(client_ip):
    if client_ip in ("127.0.0.1", SERVER_IP):
        return True
    net = ipaddress.ip_network(f"{SERVER_IP}/{LAB_SUBNET_PREFIX}", strict=False)
    return ipaddress.ip_address(client_ip) in net
