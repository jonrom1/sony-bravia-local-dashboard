# Sony BRAVIA Local Dashboard

AI-avusteisesti rakennettu paikallinen web-dashboard vanhempien Sony BRAVIA -televisioiden ohjaamiseen. Sovellus käyttää television IRCC- ja Sony JSON -rajapintoja.

## Käyttö

```bash
export SONY_TV_IP="television-ip-osoite"
export SONY_TV_PSK="television-pre-shared-key"
export SONY_TV_MAC="television-mac-osoite"  # valinnainen, Wake-on-LANia varten
python3 sony_tv_dashboard.py
```

Avaa `http://127.0.0.1:8095/`. Katso lisäohjeet tiedostosta [SONY_TV_DASHBOARD.md](SONY_TV_DASHBOARD.md).

## Turvallisuus

Älä julkaise television IP-osoitetta, MAC-osoitetta tai pre-shared keytä repositoriossa. Sovellus on tarkoitettu luotettuun lähiverkkoon: siinä ei ole käyttäjätunnistusta, HTTPS:ää tai CSRF-suojausta. Oletuksena palvelin kuuntelee vain paikallista konetta. Käytä `SONY_DASHBOARD_BIND`-asetusta vain, jos haluat sallia lähiverkon yhteydet, ja rajaa pääsy palomuurilla.

## Rajoitukset

Rajapintojen ja komentojen saatavuus vaihtelee Sony-mallin ja firmware-version mukaan. Sovellus ei sisällä televisioiden firmware-muutoksia, roottausta tai USB-käynnistystä.

## Lisenssi

Lisää projektille sopiva lisenssi ennen julkaisua. MIT-lisenssi on yksi yksinkertainen vaihtoehto, jos haluat sallia vapaan käytön ja muokkauksen.
