# DriftGuard

DriftGuard checks Intune devices against a standard, explains what is wrong, and keeps one incident per device.

- Fixed rules decide what is wrong. A local AI model only explains it, using written runbooks.
- It never changes a device.
- All device data in this repository is invented.

Run it with Python 3.13:

    python3.13 -m venv .venv
    source .venv/bin/activate
    python -m pip install -e ".[dev]"
    python -m driftguard

This is a learning project in progress. It is not connected to a real tenant yet.