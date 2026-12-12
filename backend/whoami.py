from fastapi import APIRouter, Request
from config import SERVER_IP
from network import in_lab, get_client_ip

router = APIRouter()


@router.get("/api/v1/whoami")
def whoami(request: Request):
    client_ip = get_client_ip(request)
    location = "local" if client_ip in ("127.0.0.1", SERVER_IP) else "remote"
    return {"success": True,
            "data": {"client_ip": client_ip,
                     "server_ip": SERVER_IP,
                     "location": location,
                     "in_lab": in_lab(client_ip)},
            "error": None}
