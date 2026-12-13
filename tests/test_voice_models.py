"""Finding the speech models that make setup installed (decision 013), without loading them."""

import pytest

from voice import models


def test_the_piper_voice_and_its_config_are_found() -> None:  # AC 11
    assert models.installed(*models.PIPER_VOICE).stat().st_size > 1_000_000
    assert models.installed(*models.PIPER_VOICE_CONFIG).read_text().startswith("{")


def test_a_missing_model_says_how_to_install_it() -> None:  # AC 11
    with pytest.raises(models.ModelMissing, match="make setup"):
        models.installed("http:no-such-model", "model.onnx")
    with pytest.raises(models.ModelMissing, match="make setup"):
        models.installed(models.PIPER_VOICE[0], "no-such-file.onnx")


def test_without_mise_it_says_how_to_install_it(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 11
    monkeypatch.setenv("PATH", "/nonexistent")
    with pytest.raises(models.ModelMissing, match="make setup"):
        models.installed(*models.PIPER_VOICE)
