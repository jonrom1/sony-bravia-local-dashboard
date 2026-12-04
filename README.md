# Sony BRAVIA Local Dashboard

An AI-assisted local web dashboard for controlling older Sony BRAVIA televisions through the IRCC and Sony JSON APIs.

## Usage

```bash
export SONY_TV_IP="television-ip-address"
export SONY_TV_PSK="television-pre-shared-key"
export SONY_TV_MAC="television-mac-address"  # optional, required for Wake-on-LAN
python3 sony_tv_dashboard.py
```

Open `http://127.0.0.1:8095/`. See [SONY_TV_DASHBOARD.md](SONY_TV_DASHBOARD.md) for additional instructions.

## Tested television

- Sony BRAVIA **KDL-50W828B**, 2014 model generation.
- Tested functions: IRCC remote commands, power off/on, volume and mute,
  active input, connected-device display, and Wake-on-LAN power-on.
- Available commands depend on the TV firmware. The dashboard asks the TV for
  its command list when possible and uses a safe fallback list in standby.

## TV setup and pre-shared key

The dashboard does not use a Sony account password. `SONY_TV_PSK` is the local
IP-control **pre-shared key (PSK)** configured in the television.

1. Connect the TV and the computer running the dashboard to the same trusted
   home network.
2. Give the TV a stable address, preferably with a DHCP reservation in the
   router. Put that address in `SONY_TV_IP`.
3. In the TV settings, enable network/IP control and remote control. On this
   generation the wording can vary by firmware and language; look under
   Network, Home network setup, Remote device, IP control, or BRAVIA Sync
   settings.
4. Set a local pre-shared key in the TV's IP-control settings. Put the exact
   same value in `SONY_TV_PSK`. It is not the Wi-Fi password.
5. Enable Network Standby / Remote start if the TV should be started over the
   network. `SONY_TV_MAC` is the TV's MAC address and is used for Wake-on-LAN.

Example configuration (use your own values; do not commit them):

```bash
export SONY_TV_IP="television-ip-address"
export SONY_TV_PSK="your-local-psk"
export SONY_TV_MAC="television-mac-address"  # optional, for Wake-on-LAN
python3 sony_tv_dashboard.py
```

The PSK is kept on the Python server and is never sent to the browser. Do not
publish it or expose the dashboard to the internet.

## Security

Do not commit the television's IP address, MAC address, or pre-shared key. The application is intended for a trusted local network: it has no user authentication, HTTPS, or CSRF protection. By default, the server listens only on the local machine. If you enable LAN access with `SONY_DASHBOARD_BIND`, restrict access with a firewall.

## Limitations

Available APIs and commands vary by Sony model and firmware version. This project does not modify television firmware, provide rooting, or boot Linux from USB.

## License

Add a suitable license before public distribution. MIT is one simple option if you want to permit reuse and modification.
