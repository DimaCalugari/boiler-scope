"""Boiler Scope — advanced burner/condensation monitoring for Home Assistant."""
from __future__ import annotations

from asyncio import Lock
import logging
from pathlib import Path

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv

from .const import CARD_URL, DOMAIN, VERSION
from .monitor import BoilerScope

_LOGGER = logging.getLogger(__name__)
_CARD_RESOURCE_LOCK = f"{DOMAIN}_card_resource_lock"

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type BoilerConfigEntry = ConfigEntry[BoilerScope]


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Serve the card asset and register services once."""
    hass.data[_CARD_RESOURCE_LOCK] = Lock()
    await _register_card_script(hass)

    async def _reset(call: ServiceCall) -> None:
        ids = call.data.get("entry_id")
        for entry in hass.config_entries.async_entries(DOMAIN):
            if entry.state is ConfigEntryState.LOADED and (not ids or entry.entry_id in ids):
                await entry.runtime_data.async_reset()

    hass.services.async_register(
        DOMAIN,
        "reset_statistics",
        _reset,
        schema=vol.Schema({vol.Optional("entry_id"): vol.All(cv.ensure_list, [cv.string])}),
    )
    return True


async def _register_card_script(hass: HomeAssistant) -> None:
    """Serve the JavaScript at the same URL for every boiler."""
    if not getattr(hass, "http", None):
        return

    from homeassistant.components.http import StaticPathConfig

    path = Path(__file__).parent / "frontend" / "boiler-scope-card.js"
    try:
        await hass.http.async_register_static_paths(
            [StaticPathConfig(CARD_URL, str(path), False)]
        )
    except RuntimeError as err:
        _LOGGER.warning("Could not register the Boiler Scope card URL: %s", err)


async def _register_card_resource(hass: HomeAssistant) -> None:
    """Ensure the card is available whenever a boiler entry is set up."""
    if not getattr(hass, "http", None):
        return

    url = f"{CARD_URL}?v={VERSION}"
    async with hass.data[_CARD_RESOURCE_LOCK]:
        try:
            if await _ensure_lovelace_resource(hass, url):
                return
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Could not add the Boiler Scope dashboard resource: %s", err)

        try:
            from homeassistant.components.frontend import add_extra_js_url

            add_extra_js_url(hass, url)
        except (ImportError, KeyError):
            _LOGGER.debug("Frontend unavailable for the Boiler Scope card")


def _lovelace_resources(hass: HomeAssistant):
    data = hass.data.get("lovelace")
    if data is None:
        return None
    res = getattr(data, "resources", None)
    if res is None and isinstance(data, dict):
        res = data.get("resources")
    # ResourceYAMLCollection (YAML mode) has no create/update
    return res if res is not None and hasattr(res, "async_create_item") else None


async def _ensure_lovelace_resource(hass: HomeAssistant, url: str) -> bool:
    """Create or update the card resource (storage-mode dashboards).

    Returns False when resources can't be managed (YAML mode).
    """
    resources = _lovelace_resources(hass)
    if resources is None:
        _LOGGER.info(
            "Lovelace is in YAML mode: add %s (type: module) to your resources "
            "if the Boiler Scope card does not show up", url
        )
        return False
    if not getattr(resources, "loaded", True):
        await resources.async_load()
        resources.loaded = True
    mine = [i for i in resources.async_items() if str(i.get("url", "")).split("?")[0] == CARD_URL]
    if mine:
        first, *dupes = mine
        if first.get("url") != url or first.get("type") != "module":
            await resources.async_update_item(first["id"], {"res_type": "module", "url": url})
        for d in dupes:
            await resources.async_delete_item(d["id"])
        return True
    await resources.async_create_item({"res_type": "module", "url": url})
    _LOGGER.info("Added the Boiler Scope card to the dashboard resources (%s)", url)
    return True


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove the dashboard resource when the last boiler is deleted."""
    lock = hass.data.get(_CARD_RESOURCE_LOCK)
    if lock is None:
        return
    async with lock:
        if hass.config_entries.async_entries(DOMAIN):
            return
        resources = _lovelace_resources(hass)
        if resources is None:
            return
        if not getattr(resources, "loaded", True):
            await resources.async_load()
            resources.loaded = True
        for item in resources.async_items():
            if str(item.get("url", "")).split("?")[0] == CARD_URL:
                await resources.async_delete_item(item["id"])


async def async_setup_entry(hass: HomeAssistant, entry: BoilerConfigEntry) -> bool:
    monitor = BoilerScope(hass, entry)
    await monitor.async_start()
    entry.runtime_data = monitor
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await _register_card_resource(hass)
    entry.async_on_unload(entry.add_update_listener(_reload_on_update))
    return True


async def _reload_on_update(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: BoilerConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        await entry.runtime_data.async_stop()
    return ok
