
from enum import IntFlag
DOMAIN = "water_heater"

# Home Assistant 2026.11 renamed these to native_*; the old names stop working
# in 2027.11. Refusing them here is what makes the testbench catch a regression,
# since Home Assistant itself only logs a warning until then.
DEPRECATED_MEMBERS = {
    "temperature_unit",
    "current_temperature",
    "target_temperature",
    "target_temperature_high",
    "target_temperature_low",
    "_attr_temperature_unit",
    "_attr_current_temperature",
    "_attr_target_temperature",
    "_attr_target_temperature_high",
    "_attr_target_temperature_low",
}

class WaterHeaterEntityFeature(IntFlag):
    TARGET_TEMPERATURE = 1
    OPERATION_MODE = 2

class WaterHeaterEntity:
    _attr_target_temperature_step = None

    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        deprecated = DEPRECATED_MEMBERS & set(vars(cls))
        if deprecated:
            raise RuntimeError(
                f"{cls.__qualname__} provides deprecated {sorted(deprecated)},"
                " use the native_* names"
            )

    @property
    def target_temperature_step(self):
        return self._attr_target_temperature_step
