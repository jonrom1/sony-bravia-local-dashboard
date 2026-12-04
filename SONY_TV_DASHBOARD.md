# Sony BRAVIA Dashboard

This dashboard uses the television's `IRCC` API and pre-shared key. The key stays on the Python server and is not exposed to the browser.

Do not commit the television's IP address, MAC address, or pre-shared key to GitHub. This release intentionally has no device-specific defaults.

## Start

```bash
export SONY_TV_IP="television-ip-address"
export SONY_TV_PSK="television-pre-shared-key"
export SONY_TV_MAC="television-mac-address" # optional, needed for Wake-on-LAN
SONY_TV_PORT=8095 \
  python3 sony_tv_dashboard.py
```

Open:

```text
http://localhost:8095/
```

The server listens on `127.0.0.1` by default. To use it from another trusted computer on the LAN, bind it to the server's LAN address:

```bash
SONY_DASHBOARD_BIND="192.168.1.20" python3 sony_tv_dashboard.py
```

Do not expose the port to the internet. Use a firewall when enabling LAN access.

TV IP control and the pre-shared key must be enabled. When the TV is on, the dashboard requests the model-specific command list from `getRemoteControllerInfo`. Some older models return `not power-on` in standby, so the application uses a limited fallback list in that state.

Commands are direct remote-control commands. The dashboard does not change settings automatically and sends commands only after a button press.

## Security limitations

This application is intended for a trusted local network. It has no user authentication, HTTPS, or CSRF protection. Anyone who can reach the server can send TV commands. The pre-shared key remains in the server environment and is never sent to the browser.
