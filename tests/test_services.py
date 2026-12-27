"""雷达服务的表单和后端都要能提交各型号支持的距离。"""

from pathlib import Path

import pytest
import yaml

from custom_components.mmradar.const import SERVICE_SET_RADAR
from custom_components.mmradar.services import ATTR_DEVICE_ID, SCHEMAS

SERVICES = Path(__file__).resolve().parents[1] / "custom_components" / "mmradar" / "services.yaml"


@pytest.mark.parametrize("field", ["motion_max_cm", "still_max_cm"])
def test_set_radar_distance(field: str) -> None:
    """LD2410B/C 从 0 号门起算，微动也能到 600 cm。换算距离门由固件负责。"""
    # HA 启动时可能替换 voluptuous，须在加载集成后再取异常类型。
    import voluptuous as vol

    schema = SCHEMAS[SERVICE_SET_RADAR]
    for distance in (0, 29, 200, 350, 351, 600):
        data = {ATTR_DEVICE_ID: "desk", field: distance}
        assert schema(data) == data

    for distance in (-1, 601):
        with pytest.raises(vol.Invalid):
            schema({ATTR_DEVICE_ID: "desk", field: distance})


@pytest.mark.parametrize("field", ["motion_max_cm", "still_max_cm"])
def test_set_radar_selector(field: str) -> None:
    """只放宽后端校验还不够，服务表单的滑条也要覆盖完整范围。"""
    services = yaml.safe_load(SERVICES.read_text(encoding="utf-8"))
    selector = services[SERVICE_SET_RADAR]["fields"][field]["selector"]["number"]
    assert (selector["min"], selector["max"]) == (0, 600)
