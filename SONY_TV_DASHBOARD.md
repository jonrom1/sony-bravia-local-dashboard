# Sony BRAVIA -dashboard

Tämä käyttää television `IRCC`-rajapintaa ja pre-shared keytä. Se ei sisällä TV:n tunnusta selaimessa, vaan komennot välittää Python-palvelin.

Älä tallenna television IP-osoitetta, MAC-osoitetta tai pre-shared keytä GitHubiin. Tämä julkaisuversio ei sisällä niitä oletusarvoina.

## Käynnistys

```bash
export SONY_TV_IP="television-ip-osoite"
export SONY_TV_PSK="television-pre-shared-key"
export SONY_TV_MAC="television-mac-osoite" # valinnainen, tarvitaan Wake-on-LANiin
SONY_TV_PORT=8095 \
  python3 sony_tv_dashboard.py
```

Avaa selaimella:

```text
http://localhost:8095/
```

Oletuksena palvelin kuuntelee vain paikallista konetta (`127.0.0.1`). Jos dashboardia käytetään toiselta talon verkon koneelta, käynnistä se esimerkiksi näin:

```bash
SONY_DASHBOARD_BIND="192.168.1.20" python3 sony_tv_dashboard.py
```

Älä julkaise porttia internetiin. Jos käytät dashboardia verkon yli, rajaa palomuuri vain luotettuun lähiverkkoon.

TV:n IP-ohjaus ja pre-shared key pitää olla käytössä. Dashboard hakee television oman `getRemoteControllerInfo`-listan silloin, kun TV on päällä. Standby-tilassa tämä W828B palauttaa kyseiseen kyselyyn `not power-on`, joten sovellus käyttää rajattua aiemmin talteen otettua varalistaa.

Dashboardin komennot ovat suoria kaukosäädinkomentoja. Se ei tee automaattisia asetusten muutoksia eikä lähetä komentoja ilman käyttäjän painallusta.

## Tietoturvarajoitukset

Sovellus on tarkoitettu luotettuun lähiverkkoon. Siinä ei ole käyttäjätunnistusta, HTTPS:ää tai CSRF-suojausta. Pre-shared key pysyy palvelimen ympäristömuuttujassa eikä sitä lähetetä selaimelle, mutta palvelimeen pääsevä käyttäjä voi lähettää TV-komentoja.
