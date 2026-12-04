# Sony BRAVIA Dashboard

This dashboard uses the television's `IRCC` API and pre-shared key. The key stays on the Python server and is not exposed to the browser.

Do not commit the television's IP address, MAC address, or pre-shared key to GitHub. This release intentionally has no device-specific defaults.

## What this project is

This is a locally tested integration project, **vibe-coded with Codex**, for
controlling and observing an older Sony BRAVIA television. AI was used for
research, code generation, documentation, and iteration; the implementation
was then inspected and tested against the real KDL-50W828B television. It is
not an official Sony product, a firmware replacement, or a root exploit.

The work covered discovery on a private LAN, authentication with the local
PSK, IRCC remote commands, JSON status queries, input and HDMI-device
detection, standby behaviour, and Wake-on-LAN power-on. Device-specific
credentials are deliberately not part of this repository.

## Tested model

This project has been tested with a Sony BRAVIA **KDL-50W828B** from the 2014
model generation. The tested setup uses the TV's IRCC interface with
`X-Auth-PSK`. Other BRAVIA models may expose different commands or settings.

## Configure the television

The TV and the dashboard computer must be on the same trusted LAN.

1. Assign the TV a stable IP address, preferably by creating a DHCP
   reservation in the router.
2. Enable the TV's network/IP remote-control feature. Depending on the TV's
   language and firmware, the menu can be labelled **IP control**, **Remote
   device**, **Home network setup**, or **Network remote control**. Also enable
   **Network Standby** or **Remote start** if network power-on is required.
3. In the same IP-control settings, set a **Pre-Shared Key (PSK)**. This is a
   local code for Sony's IP-control API, not the Wi-Fi password and not a Sony
   account password.
4. Use exactly the same PSK in the server environment as `SONY_TV_PSK`.
5. For Wake-on-LAN, set `SONY_TV_MAC` to the TV's MAC address. Power-on also
   depends on network standby/remote start being enabled and the TV accepting
   Wake-on-LAN on the local network.

If the TV menu uses different wording, the important settings are: network
remote/IP control enabled, a PSK configured, and network standby enabled for
power-on. Do not forward the TV API or dashboard port from the router to the
public internet.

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

`SONY_TV_IP` is the television's address. `SONY_TV_PSK` must match the PSK in
the television. `SONY_TV_MAC` is only used to send a Wake-on-LAN packet.
`SONY_TV_PORT` is the local dashboard web-server port; it is not the Sony TV
API port. `SONY_DASHBOARD_BIND` controls which computer interface serves the
dashboard and defaults to localhost.

TV IP control and the pre-shared key must be enabled. When the TV is on, the dashboard requests the model-specific command list from `getRemoteControllerInfo`. Some older models return `not power-on` in standby, so the application uses a limited fallback list in that state.

Commands are direct remote-control commands. The dashboard does not change settings automatically and sends commands only after a button press.

## What was tested

The tested workflow is:

1. Discover the TV and configure a stable local address.
2. Enable Sony IP control and set a local PSK on the TV.
3. Authenticate IRCC and JSON requests with `X-Auth-PSK`.
4. Send power, navigation, volume, input, and media commands.
5. Read power, audio, model/interface, active-input, and connected-device
   information.
6. Use Wake-on-LAN together with the Sony power-on command where network
   standby permits it.

The TV's standby state matters: on this model, `getRemoteControllerInfo` may
return an authorization or `not power-on` response while the TV is asleep. The
dashboard then uses common fallback IRCC commands and refreshes the full list
after the TV is awake.

## What is not included

The repository does not include a root method, a Debian USB image, custom TV
firmware, arbitrary remote-control blocking, or a complete application-blocking
mechanism. The local APIs provide remote commands and status, but they do not
turn this model into a modern Android/Google TV platform.

## Troubleshooting setup

- `401`, `403`, or `500` with an authorization error usually means that IP
  control is disabled or the PSK does not exactly match.
- A TV that is in standby can report `not power-on` for its full command list;
  the dashboard then uses its fallback commands until the TV is awake.
- If Power On does not work, check Network Standby / Remote start, the MAC
  address, and that both devices are on the same LAN.

## Security limitations

This application is intended for a trusted local network. It has no user authentication, HTTPS, or CSRF protection. Anyone who can reach the server can send TV commands. The pre-shared key remains in the server environment and is never sent to the browser.
