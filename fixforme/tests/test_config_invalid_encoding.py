import pytest

from fixforme.cli.config_file import load_config


def test_invalid_utf8_config_uses_the_public_load_error_contract(tmp_path):
    (tmp_path / "fixforme.yaml").write_bytes(b"provider: \xff\n")
    with pytest.raises(ValueError, match=r"Could not read fixforme\.yaml"):
        load_config(tmp_path)


def test_cli_identifies_the_invalidly_encoded_config(tmp_path):
    from fixforme.tests.test_cli_config_read_errors import _run

    (tmp_path / "fixforme.yaml").write_bytes(b"provider: \xff\n")
    result = _run(tmp_path)
    assert result.returncode == 1
    assert "Config error: Could not read fixforme.yaml:" in result.stderr
    assert "Traceback" not in result.stderr
    assert "Dry run" not in result.stdout
