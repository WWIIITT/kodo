import os
from unittest.mock import patch

from scripts import run_provider_experiments


def test_provider_experiment_script_loads_dotenv_before_running(tmp_path):
    package_env = tmp_path / "kodo"
    package_env.mkdir()
    (package_env / ".env").write_text(
        "\n".join(
            [
                "OPENAI_API_KEY=sk-from-provider-dotenv",
                "OPENAI_MODEL=dotenv-provider-model",
            ]
        ),
        encoding="utf-8",
    )
    output_path = tmp_path / "artifacts" / "provider-experiments.json"
    captured = {}

    def fake_run_provider_experiments(**kwargs):
        captured["api_key"] = os.environ.get("OPENAI_API_KEY")
        captured["model"] = os.environ.get("OPENAI_MODEL")
        captured["kwargs"] = kwargs
        return {"providers": []}

    with patch.object(run_provider_experiments, "ROOT", tmp_path), patch.dict(os.environ, {}, clear=True), patch.object(
        run_provider_experiments,
        "run_provider_experiments",
        side_effect=fake_run_provider_experiments,
    ):
        exit_code = run_provider_experiments.main(["--output-json", str(output_path)])

    assert exit_code == 0
    assert captured["api_key"] == "sk-from-provider-dotenv"
    assert captured["model"] == "dotenv-provider-model"
    assert output_path.exists()
