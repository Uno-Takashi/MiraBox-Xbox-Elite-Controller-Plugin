"""Known models and the short id (data-model.md Controller)."""

from elite_controller.domain.models import VENDOR, model_name, short_id


def test_known_models():
    assert VENDOR == "045E"
    assert [model_name("045E", p) for p in ("0B22", "0b13", "0B20")] == ["ELITE 2", "XBOX", "XBOX ONE"]


def test_other_devices_are_not_controllers():
    assert model_name("045E", "0823") is None  # a mouse of the same maker
    assert model_name("054C", "0B22") is None


def test_the_short_id_hides_the_address():
    a = short_id("0123456789AB")
    assert a == short_id("01:23:45:67:89:ab") and len(a) == 8 and int(a, 16) >= 0
    assert a != short_id("0123456789AC") and a.upper() not in "0123456789AB"
