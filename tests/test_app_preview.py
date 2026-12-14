from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(
    (ROOT / "app" / "artifacts" / "manifest.json").exists(),
    reason="the full app is enabled when its deployment artifacts are present",
)


def test_app_shows_research_preview_without_artifacts():
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=60).run()

    assert not at.exception, at.exception
    assert [metric.value for metric in at.metric] == ["138,373", "9,454", "27,579", "2,186"]
    info = "\n".join(element.value for element in at.info)
    assert "Interactive prescription checking and brand-name screening are not enabled" in info
    warning = "\n".join(element.value for element in at.warning)
    assert "not medical advice" in warning
