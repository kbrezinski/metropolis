from metropolis import config as config_mod
from metropolis.config import (
    RuntimeConfig,
    apply_runtime_config,
)


def test_apply_runtime_config_normalizes_auto_device(monkeypatch):
    monkeypatch.setattr(config_mod.torch.cuda, "is_available", lambda: False)

    normalized = apply_runtime_config(RuntimeConfig(device="auto"))

    assert normalized.device == "cpu"
    assert normalized.seed == 1337
