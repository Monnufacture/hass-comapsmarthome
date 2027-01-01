# hass-comapsmarthome

Home Assistant custom component for **Comap Smart Home** thermostats (formerly **Qivivo**).

Personal fork of [rbiremon/hass-comapsmarthome](https://github.com/rbiremon/hass-comapsmarthome) (v1.1.3), with a planning select and an absence switch inspired by the (now deleted) jhenninot fork discussed on the [HACF forum](https://forum.hacf.fr/t/integration-qivivo-comap-smart-home/15630).

## Supported features

* Multi-zone support (thermostat zones and pilot wire zones)
* Thermostat zone: set temperature, current temperature and humidity
* Pilot wire zone: set preset mode (Confort, Confort -1, Confort -2, Eco, Hors gel, Arret)
* Global heating on/off switch
* **Absence switch** (leave home / return home)
* **Planning select**: lists the plannings of your Comap installation and applies the chosen one to all zones in one click
* Presence binary sensors for zones with presence detection
* Services `comapsmarthome.set_away` / `comapsmarthome.set_home`
* Entity service `set_schedule` on climate entities (per-zone planning)

## Known limitations

* Multiple housings are not supported (the first housing is used)
* Any manual instruction is set for 2 hours by default
* Applying a planning cancels temporary orders (this is Comap behavior)
* The absence switch is optimistic: the API exposes no read endpoint, so the state reflects your commands only
* If zones do not all share the same planning, the select shows no current option
* Each platform creates its own API client (several logins), inherited from the original design

## Authentication notes

Authentication uses AWS Cognito with the client_id of the Comap web app (app.comapsmarthome.com). If Comap rotates this client_id, setup fails with an authentication error. To fix it: intercept the web app traffic with a proxy (e.g. mitmproxy), read the current ClientId in the InitiateAuth call, and update the default clientid in custom_components/comapsmarthome/comap.py.

## Installation

### HACS

1. HACS > Custom repositories
2. Add https://github.com/Monnufacture/hass-comapsmarthome with category **Integration**
3. Install **Comap Smart Home**, restart Home Assistant
4. Settings > Devices & Services > Add Integration > search **comapsmarthome**
5. Enter the credentials of your Comap Smart Home mobile app

### Manual

Copy `custom_components/comapsmarthome` into the `custom_components` directory of your Home Assistant configuration, restart Home Assistant, then configure as above.

## Credits

* [rbiremon](https://github.com/rbiremon) - original integration (Apache-2.0)
* jhenninot - author of the deleted fork that inspired the planning select and absence switch
