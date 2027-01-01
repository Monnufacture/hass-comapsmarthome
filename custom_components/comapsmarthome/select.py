"""Select entity to apply a Comap planning (schedule) to all zones."""
from datetime import timedelta
import logging

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo

from .comap import ComapClient
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(minutes=5)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities,
) -> None:
    config = hass.data[DOMAIN][config_entry.entry_id]
    client = ComapClient(username=config[CONF_USERNAME], password=config[CONF_PASSWORD])
    async_add_entities([ComapPlanningSelect(client)], update_before_add=True)


class ComapPlanningSelect(SelectEntity):
    """Select listing the available plannings and applying the choice to all zones."""

    _attr_icon = "mdi:calendar-clock"

    def __init__(self, client: ComapClient) -> None:
        super().__init__()
        self.client = client
        self.housing = client.housing
        self._current_option = None
        self._options = []
        self._schedules = {}

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device info."""
        return DeviceInfo(
            identifiers={
                # Serial numbers are unique identifiers within a specific domain
                (DOMAIN, self.housing)
            },
            name="Comap Smart Home",
            manufacturer="comap",
        )

    @property
    def name(self) -> str:
        """Return the name of the entity."""
        return "Planning"

    @property
    def unique_id(self) -> str:
        """Return the unique ID of the entity."""
        return self.housing + "_planning"

    @property
    def options(self):
        """Return the available plannings."""
        return self._options

    @property
    def current_option(self):
        """Return the current planning (None if zones are mixed)."""
        return self._current_option

    async def async_update(self):
        """Refresh the list of plannings and the active one."""
        schedules = await self.client.get_schedules()
        self._schedules = {
            schedule.get("title", schedule["id"]): schedule["id"]
            for schedule in schedules
        }
        self._options = list(self._schedules.keys())

        active = await self.client.get_active_schedules()
        id_to_title = {v: k for k, v in self._schedules.items()}
        titles = [
            id_to_title[zone["schedule_id"]]
            for zone in active
            if zone.get("schedule_id") in id_to_title
        ]
        if titles and all(title == titles[0] for title in titles):
            self._current_option = titles[0]
        else:
            self._current_option = None

    async def async_select_option(self, option: str) -> None:
        """Apply the selected planning to every zone."""
        schedule_id = self._schedules[option]
        zones = await self.client.get_zones()
        for zone in zones.get("zones", []):
            try:
                await self.client.set_schedule(zone["id"], schedule_id)
            except Exception as err:  # noqa: BLE001
                _LOGGER.warning(
                    "Could not apply planning '%s' to zone %s: %s",
                    option,
                    zone.get("title", zone["id"]),
                    err,
                )
        self._current_option = option
        self.async_write_ha_state()
