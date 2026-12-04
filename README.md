
# Sony BRAVIA Local Dashboard
<img width="1110" height="1704" alt="Bravia_dash" src="https://github.com/user-attachments/assets/04cf5809-8a91-46f5-8ef4-fdd43f2a3075" />

> A local web dashboard for controlling and monitoring older Sony BRAVIA
> televisions through their native network APIs.

**Status:** Experimental · **Tested model:** Sony BRAVIA KDL-50W828B (2014)

This is an independent community project and is not affiliated with or
endorsed by Sony.

## Overview

This project provides a lightweight Python dashboard for Sony BRAVIA TVs that
support Sony's local IRCC and JSON interfaces. It is designed for a trusted
home network and uses only the Python standard library.

The dashboard keeps the TV's pre-shared key on the server and provides a
browser interface for remote-control commands and basic device status.

## Features

- Power off and network-assisted power on
- Wake-on-LAN support
- Volume, mute, channel, navigation, media, and input controls
- Active-input and connected-device status
- TV model and power-state display
- Dynamic model-specific IRCC command discovery
- Standby fallback commands for older firmware
- No browser-side exposure of the TV's PSK

## Tested hardware

The primary test device is a **Sony BRAVIA KDL-50W828B**, a 2014 model
generation. The following functions have been tested with that device:

- IRCC remote commands
- Power off and network-assisted power on
- Volume and mute
- Input selection
- Active input and connected HDMI-device detection
- Wake-on-LAN

Sony command availability varies by model and firmware. Other BRAVIA models
may expose different commands or require different TV settings.

## Requirements

- Python 3.10 or newer
- A Sony BRAVIA TV with compatible local IP-control support
- TV and dashboard host on the same trusted LAN, or a correctly routed VPN
- IP control enabled on the TV
- A TV-configured pre-shared key (PSK)
- TV MAC address for Wake-on-LAN power-on (optional)

## Quick start

Clone the repository and configure the TV connection in the shell environment:

```bash
git clone https://github.com/jonrom1/sony-bravia-local-dashboard.git
cd sony-bravia-local-dashboard

export SONY_TV_IP="television-ip-address"
export SONY_TV_PSK="television-pre-shared-key"
export SONY_TV_MAC="television-mac-address"  # optional, for Wake-on-LAN

python3 sony_tv_dashboard.py
```

Open:

```text
http://127.0.0.1:8095/
```

See [SONY_TV_DASHBOARD.md](SONY_TV_DASHBOARD.md) for the complete setup and
troubleshooting guide.

## Configuration

| Variable | Required | Description |
| --- | --- | --- |
| `SONY_TV_IP` | Yes | TV's local IP address or hostname |
| `SONY_TV_PSK` | Yes | PSK configured in the TV's IP-control settings |
| `SONY_TV_MAC` | No | TV MAC address used for Wake-on-LAN |
| `SONY_TV_PORT` | No | Dashboard port; default `8095` |
| `SONY_DASHBOARD_BIND` | No | Listen address; default `127.0.0.1` |

To access the dashboard from another trusted LAN device, bind it to the
server's LAN address or to `0.0.0.0` and restrict the port with a firewall:

```bash
SONY_DASHBOARD_BIND="192.168.1.20" python3 sony_tv_dashboard.py
```

`SONY_TV_PSK` is not a Sony account password and not the Wi-Fi password. It is
the local credential used in the `X-Auth-PSK` HTTP header.

## TV setup

Menu names vary by language and firmware. Enable the TV's network/IP remote
control feature and configure a local pre-shared key. Relevant labels may
include **IP control**, **Remote device**, **Home network setup**, or **Network
remote control**.

For network power-on, also enable **Network Standby** or **Remote start** if
the TV provides that option. Reserve the TV's IP address in the router so the
dashboard does not lose its target after a DHCP change.

## Security

This application is intended for a trusted local network. It does not provide
user authentication, HTTPS, or CSRF protection. Anyone who can reach the
dashboard can send TV commands.

- Never commit the TV's IP address, MAC address, or PSK.
- Do not forward the dashboard or TV API ports to the public internet.
- Use a firewall or VPN when remote access is needed.
- Keep the PSK in environment variables or another local secret store.

## Known limitations

- Sony APIs and command lists differ between models and firmware versions.
- Some older TVs reject command-list queries while in standby; the dashboard
  then uses a limited fallback list.
- Wake-on-LAN depends on the TV's network-standby implementation and may
  require wired Ethernet.
- This project does not root the TV, install Debian, replace firmware, block
  arbitrary remote-control movements, or provide general application blocking.

## Development note

This repository is **vibe-coded with Codex**. Codex was used for research,
code generation, documentation, and iteration. The implementation was then
inspected and tested against a real television on a private home network.

## License

This project is released under the [MIT License](LICENSE). The license applies
to the original code and documentation in this repository. Sony, BRAVIA, and
related marks belong to their respective owner.
