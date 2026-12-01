"""Constants for Boiler Scope."""
from __future__ import annotations

DOMAIN = "boiler_scope"
VERSION = "1.0.2"

# Config (entities) — set in config flow
CONF_NAME = "name"
CONF_BURNER = "burner_entity"
CONF_BURNER_ON_STATE = "burner_on_state"
CONF_FLOW_TEMP = "flow_temp_entity"
CONF_RETURN_TEMP = "return_temp_entity"
CONF_OUTDOOR_TEMP = "outdoor_temp_entity"
CONF_SEASON_ENTITY = "season_entity"
CONF_SEASON_STATE = "season_state"
CONF_FLOW_SETPOINT = "flow_setpoint_entity"
CONF_THERMOREG = "thermoregulation_entity"
CONF_FLAME = "flame_entity"
CONF_DHW = "dhw_entity"  # on while the boiler makes domestic hot water
CONF_MODULATION = "modulation_entity"  # burner modulation, %
CONF_POWER_MAX = "max_power_kw"  # heat output at 100 % modulation, kW
CONF_POWER_MIN = "min_power_kw"  # heat output at the lowest modulation, kW
CONF_STARTS = "burner_starts_entity"  # the boiler's own ignition counter
CONF_GAS = "gas_entity"  # gas meter (total increasing), m³ or kWh
CONF_THERMOREG_STATE = "thermoregulation_on_state"

# Options (tuning) — editable later
CONF_SHORT_CYCLE_MIN = "short_cycle_minutes"
CONF_RETURN_THRESHOLD = "return_threshold"
CONF_RETURN_HOT_MINUTES = "return_hot_minutes"
CONF_NOTIFY_SERVICE = "notify_service"
CONF_MIN_BURN_SECONDS = "min_burn_seconds"
CONF_TARGET_ONLY_BURNING = "target_only_burning"

DEFAULT_BURNER_ON_STATE = "on"
DEFAULT_SEASON_STATE = "on"
DEFAULT_SHORT_CYCLE_MIN = 10
DEFAULT_RETURN_THRESHOLD = 53.0
DEFAULT_RETURN_HOT_MINUTES = 15
DEFAULT_NOTIFY_SERVICE = ""
DEFAULT_MIN_BURN_SECONDS = 20
DEFAULT_TARGET_ONLY_BURNING = True

# Hours with the burner entity unavailable for longer than this are left out
# of the heating curve and the "complete day" check.
MAX_NA_S_PER_HOUR = 600
# Flow targets below this are a sensor reporting 0 / garbage, never a setpoint.
MIN_VALID_FLOW_TARGET = 10.0

# Flame entity: a burn the cloud flame sensor missed shows up as a jump in
# the flow temperature while there is heat demand and no flame is reported.
FLAME_INFER_RISE = 4.0  # °C between two flow readings
FLAME_INFER_S = 60  # burn time credited to such an ignition
FLAME_INFER_GUARD_S = 120  # ignore jumps this soon after a reported flame
# Flame entity unavailable (cloud integration still loading, outage): count no
# burn at first, fall back to the demand only after this long.
FLAME_NA_FALLBACK_S = 600

# Modulation at or below this is "running at minimum"
MOD_LOW_PCT = 10.0

# Retention
CYCLE_RETENTION_HOURS = 7 * 24
DAILY_RETENTION_DAYS = 60
SAMPLE_INTERVAL_SECONDS = 60

STORAGE_VERSION = 1

EVENT_SHORT_CYCLE = f"{DOMAIN}_short_cycle"
EVENT_CONDENSATION_LOST = f"{DOMAIN}_condensation_lost"
EVENT_CYCLE_END = f"{DOMAIN}_cycle_end"
EVENT_REGULATION = f"{DOMAIN}_regulation_changed"

MODE_CURVE = "weather_compensation"
MODE_FIXED = "fixed"

SIGNAL_UPDATE = f"{DOMAIN}_update_{{}}"

STATUS_HEATING = "heating"
STATUS_IDLE = "idle"
STATUS_DEMAND = "demand"  # heat demand, flame off (flame entity configured)
STATUS_DHW = "hot_water"  # the boiler is making domestic hot water (DHW entity configured)
STATUS_OFF_SEASON = "off_season"
STATUS_UNAVAILABLE = "unavailable"

CARD_URL = f"/{DOMAIN}/boiler-scope-card.js"
