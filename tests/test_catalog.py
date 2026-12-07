from connect_lab.generate import build_catalog


def test_checksum_stable() -> None:
    a = build_catalog()
    b = build_catalog()
    assert a.checksum == b.checksum
    assert len(a.orders) == 801
    assert len(a.events) == 1600
