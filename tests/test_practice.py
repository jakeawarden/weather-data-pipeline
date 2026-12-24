def test_addition():
    assert 2 + 3 == 5

def is_valid_humidity(humidity):
    return 0 <= humidity <= 100

def test_valid_humidity():
    humidity = 65

    result = is_valid_humidity(humidity)

    assert result == True

