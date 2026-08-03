from sistema_contable.config import IGV_TASA, settings


def test_settings_cargan() -> None:
    assert settings.database_url
    assert IGV_TASA == "0.18"
