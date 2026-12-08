from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(not (ROOT / "artifacts/evaluation.json").exists(), reason="Run pipeline before dashboard integration checks")
def test_dashboard_default_filters_and_recommendation_modes():
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(str(ROOT / "app/dashboard.py"), default_timeout=90).run()
    assert not app.exception
    assert len(app.metric) == 5
    app.sidebar.selectbox[0].set_value("18–24").run()
    assert not app.exception
    app.sidebar.selectbox[2].set_value("Comedy").run()
    assert not app.exception
    app.sidebar.radio[0].set_value("Chọn phim yêu thích").run()
    assert not app.exception
    app.button[0].click().run()
    assert not app.exception
    assert len(app.metric) == 6
