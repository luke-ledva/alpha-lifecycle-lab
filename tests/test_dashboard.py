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
    app.selectbox[5].set_value(0.5).run()
    app.selectbox[6].set_value(12).run()
    app.selectbox[7].set_value(2.0).run()
    app.selectbox[8].set_value(4).run()
    app.selectbox[9].set_value(4).run()
    app.slider[1].set_value(0).run()
    assert not app.exception
