import yaml
from pathlib import Path

def load_devices():
    config_path = Path(__file__).resolve().parent.parent.parent / "config" / "devices.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

DEVICES_CONFIG = load_devices()

def get_device_by_key(key: str):
    return DEVICES_CONFIG.get("devices", {}).get(key)

def get_all_switch_tors():
    return DEVICES_CONFIG.get("switch_tors", [])

def get_switch_tor_by_id(device_id: str):
    for sw in get_all_switch_tors():
        if sw["device_id"] == device_id or sw["id"] == device_id:
            return sw
    return None
