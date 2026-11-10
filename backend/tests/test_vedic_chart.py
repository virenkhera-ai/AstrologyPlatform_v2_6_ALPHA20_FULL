from app.domain.vedic_chart import classify_sidereal_longitude

def test_zero_degree_is_mesha_ashwini_pada_one():
    x=classify_sidereal_longitude(0)
    assert x["rashi"]=="Mesha"
    assert x["nakshatra"]=="Ashwini"
    assert x["pada"]==1

def test_nakshatra_boundary():
    x=classify_sidereal_longitude(360/27)
    assert x["nakshatra"]=="Bharani"
    assert x["pada"]==1

def test_wraps_at_360():
    x=classify_sidereal_longitude(359.9999)
    assert x["rashi"]=="Meena"
    assert x["nakshatra"]=="Revati"
    assert x["pada"]==4
