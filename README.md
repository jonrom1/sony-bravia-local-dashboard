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

## Security

Do not commit the television's IP address, MAC address, or pre-shared key. The application is intended for a trusted local network: it has no user authentication, HTTPS, or CSRF protection. By default, the server listens only on the local machine. If you enable LAN access with `SONY_DASHBOARD_BIND`, restrict access with a firewall.

## Limitations

Available APIs and commands vary by Sony model and firmware version. This project does not modify television firmware, provide rooting, or boot Linux from USB.

## License

Add a suitable license before public distribution. MIT is one simple option if you want to permit reuse and modification.
