from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard_controls():
    root = Path(__file__).resolve().parents[1]
    app = AppTest.from_file(str(root / "dashboard/app.py"), default_timeout=20).run()
    assert not app.exception
    app.selectbox[0].set_value(1.0).run()
    app.selectbox[2].set_value("random").run()
    app.slider[0].set_value(100).run()
    assert not app.exception
    app.selectbox[3].set_value(0.95).run()
    app.selectbox[4].set_value(1.0).run()
    assert not app.exception
