"""Sensorer for Scanfit."""
from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, METRICS


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    vals = (coordinator.data or {}).get("values") or {}
    keys = list(METRICS) + [k for k in vals if k not in METRICS and k[:2].isdigit() and int(k[:2]) < 43]
    entities = [ScanfitMetric(coordinator, entry, k) for k in keys]
    entities.append(ScanfitLastWeighing(coordinator, entry))
    async_add_entities(entities)


class _Base(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id or entry.entry_id)},
            name="Scanfit kropsscanner",
            manufacturer="Scanfit (Lefu)",
            model="Kropsscanner",
        )


class ScanfitMetric(_Base):
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, entry, key: str) -> None:
        super().__init__(coordinator, entry)
        self._key = key
        name, unit, icon, prec = METRICS.get(key, (key[3:].replace("-", " ").capitalize(), None, "mdi:human", 1))
        self._attr_name = name
        self._attr_native_unit_of_measurement = unit
        self._attr_icon = icon
        self._attr_suggested_display_precision = prec
        self._attr_unique_id = f"{entry.unique_id or entry.entry_id}_{key}"
        if unit == "kg":
            self._attr_device_class = SensorDeviceClass.WEIGHT
        # Kun de vigtigste er slået til som standard.
        self._attr_entity_registry_enabled_default = key in {
            "01-body-weight", "02-muscle-mass", "03-fat-mass", "04-water-percentage",
            "10-visceral-fat", "17-bmi", "42-bmr", "06-body-age", "14-bone-mass",
            "19-skeletal-muscle-mass", "20-body-score",
        }

    @property
    def native_value(self):
        vals = (self.coordinator.data or {}).get("values") or {}
        v = vals.get(self._key)
        return float(v) if isinstance(v, (int, float)) else None


class ScanfitLastWeighing(_Base):
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:clock-check-outline"
    _attr_name = "Seneste vejning"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.unique_id or entry.entry_id}_last_weighing"

    @property
    def native_value(self):
        return (self.coordinator.data or {}).get("date")
