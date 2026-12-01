# Boiler Scope

Boiler Scope monitors burner cycles, short cycling, runtime, and duty cycle in Home Assistant. It includes a full and compact dashboard card. Optional boiler entities enable reports for flame versus heat demand, flow and return temperatures, condensing time, modulation, estimated heat output, gas consumption, and boiler starts.

## Install from Home Assistant Marketplace

Once Boiler Scope has been published to a public GitHub repository, you can install it from Home Assistant 2026.11 or newer.

1. Open **Settings → Marketplace → Add from link**.
2. Connect GitHub if prompted, then paste the Boiler Scope repository URL and select **Add**. Choose **Integration** if the Marketplace asks for a type.
3. Open **Boiler Scope** in Marketplace and select **Install**. Complete setup with the burner or heat-demand entity for your boiler. You can also open setup later from **Settings → Devices & services → Add integration**.

[Home Assistant Marketplace custom repositories](https://www.home-assistant.io/integrations/marketplace/#custom-repositories)

## Install manually

1. Extract `Boiler-Scope-v1.0.6.zip` on your computer.
2. Copy the extracted `custom_components/boiler_scope` folder into the `custom_components` folder on your Home Assistant server, alongside `configuration.yaml`. Create `custom_components` if needed. On Home Assistant OS, the resulting manifest path should be `/config/custom_components/boiler_scope/manifest.json`.
3. Restart Home Assistant. Go to **Settings → Devices & services → Add integration** and search for **Boiler Scope**.
4. Give the boiler a name and select an existing entity that indicates burner firing or heat demand. Set **State meaning burner on** to the value that represents active heating. Use `on` for a switch or binary sensor, `heating` for a climate entity's `hvac_action`, or a threshold such as `>60` for a numeric power sensor.
5. Save. Open the new device and check that its **Status** changes between **Idle** and **Heating** as your selected signal changes.

The [Home Assistant configuration guide](https://www.home-assistant.io/docs/configuration/) explains how to access the configuration folder and restart Home Assistant. For Home Assistant Container, copy the files to the host directory mounted as `/config`.

## Add the dashboard card

1. Finish setting up Boiler Scope under **Settings → Devices & services**. Reload your browser once the boiler's **Status** sensor exists. Open a dashboard and choose **Edit dashboard → Add card → By card → Boiler Scope**.
2. Choose the **Status** sensor created by Boiler Scope. You can find its exact entity ID on the integration's device page. Select **Full** for the tabs and graphs or **Compact** for a smaller card.

For a double-width card on a Sections dashboard, edit the section and set its width to two columns. In the card's **Layout** tab, enable **Use recommended size** or **Full width**. Full mode will fill the section and the charts will resize to the space available. [Home Assistant card sizing](https://www.home-assistant.io/dashboards/cards/#resizing-a-card)

You can also add a manual card with the following YAML. Replace `sensor.boiler_status` with the entity ID from your installation.

```yaml
type: custom:boiler-scope-card
entity: sensor.boiler_status
mode: full
```

Boiler Scope registers the JavaScript module automatically on dashboards with resources managed in the UI. If the card is missing after a reload, check **Settings → Dashboards → ⋮ → Resources** for `/boiler_scope/boiler-scope-card.js?v=1.0.6` as a **JavaScript module**. Add the entry if it is missing. If you manage resources in YAML, add that same URL to your existing `lovelace.resources` list with `type: module` and reload resources or restart. [Home Assistant resource registration](https://contributors.home-assistant.io/frontend/custom-ui/resources/)

The 24-hour chart uses raw flow, return, and target readings from Home Assistant Recorder. Each reading is held until the next recorded state, and unavailable states appear as gaps. Hover or tap to see the original values and units. Make sure the source temperature entities are included in Recorder if you want historical lines.

## Add optional sensors

Use **Reconfigure** on the integration entry to add or change input entities. Use **Configure** to change thresholds and notifications.

| Input | What it enables |
| --- | --- |
| Separate flame signal | Set the main entity to heat demand and select the flame sensor separately to see individual ignitions during one call for heat. A relay by itself measures heat demand. |
| Domestic hot water active | Excludes domestic-hot-water burns from space-heating totals. |
| Flow and return temperatures | Flow–return temperature difference, with condensing statistics and a hot-return alert when a return sensor is present. |
| Flow target and boiler thermoregulation state | Actual-versus-target measurements with a flow sensor, plus the boiler's regulation mode if configured. |
| Outdoor temperature sensor | Outdoor correlation, degree-day metrics, and the observed heating-curve chart when a flow target is also configured. |
| Modulation and rated heating power | Modulation statistics and estimated heat output and energy when power is provided. |
| Boiler starts counter or gas meter | Counts and consumption from the boiler's own readings. |

If you used Boiler Monitor previously, add Boiler Scope as a separate integration and point any dashboard cards or automations you want to switch over at the new entities. Boiler Scope starts its own statistics history under the `boiler_scope` domain.

## Source and tests

The integration is in `custom_components/boiler_scope`. The tests simulate Home Assistant entity changes and boiler cycles. On Linux with Python 3.13, install `requirements_test.txt` and run `python -m pytest -q`.

Boiler Scope is based on [Boiler Monitoring for Home Assistant](https://github.com/sandreialexandru/Boiler-Monitoring-for-Home-Assistant/tree/67da90df89c9d4951b41c8c4122c249eb51d286a) and distributed under the included MIT license.
