from datetime import datetime, timezone
from app.domain.astrology_policy import AstrologyPolicy
from app.domain.swisseph_provider import SwissEphemerisProvider

class FakeSwe:
    SIDM_LAHIRI=1; SIDM_RAMAN=2; SIDM_KRISHNAMURTI=3
    GREG_CAL=1; FLG_SWIEPH=2; FLG_SPEED=4; FLG_SIDEREAL=8
    SUN=0; MOON=1; MERCURY=2; VENUS=3; MARS=4; JUPITER=5; SATURN=6
    URANUS=7; NEPTUNE=8; PLUTO=9; MEAN_NODE=10; TRUE_NODE=11
    version="fake-1"
    def set_sid_mode(self,*args): self.sid_mode=args
    def set_ephe_path(self,*args): self.path=args
    def julday(self,*args): return 2460000.0
    def calc_ut(self,jd,body,flags):
        return ((body*10.0, 1.0, 1.0, -0.1 if body == self.MARS else 0.2, 0, 0), flags)
    def houses_ex(self,jd,flags,lat,lon,hsys):
        return (tuple(float(i*30) for i in range(1,13)),
                (125.5, 215.2, 100.0, 20.0, 0, 0, 0, 0))

def test_adapter_requires_license_acknowledgement(monkeypatch):
    monkeypatch.setenv("ASTROLOGY_LICENSE_ACKNOWLEDGED","false")
    try:
        SwissEphemerisProvider(AstrologyPolicy(), FakeSwe())
        assert False, "should require explicit license acknowledgement"
    except RuntimeError as exc:
        assert "license" in str(exc).lower()

def test_adapter_calculates_sidereal_positions_and_ketu(monkeypatch):
    monkeypatch.setenv("ASTROLOGY_LICENSE_ACKNOWLEDGED","true")
    swe=FakeSwe()
    provider=SwissEphemerisProvider(AstrologyPolicy(), swe)
    result=provider.calculate_geocentric_positions(
        datetime(2026,1,1,tzinfo=timezone.utc), 28.6, 77.2,
        ("SUN","MARS","RAHU","KETU"))
    assert result.provider == "swisseph"
    assert len(result.positions) == 4
    rahu=next(x for x in result.positions if x.body=="RAHU")
    ketu=next(x for x in result.positions if x.body=="KETU")
    assert ketu.longitude_degrees == (rahu.longitude_degrees+180)%360
    assert next(x for x in result.positions if x.body=="MARS").is_retrograde is True


def test_adapter_returns_sidereal_ascendant_and_cusps(monkeypatch):
    monkeypatch.setenv("ASTROLOGY_LICENSE_ACKNOWLEDGED","true")
    provider=SwissEphemerisProvider(AstrologyPolicy(), FakeSwe())
    houses=provider.calculate_houses(datetime(2026,1,1,tzinfo=timezone.utc),28.6,77.2)
    assert houses["ascendant_longitude"] == 125.5
    assert houses["house_system"] == "WHOLE_SIGN"
    assert len(houses["house_cusps"]) == 12
