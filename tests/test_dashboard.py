from pathlib import Path
from streamlit.testing.v1 import AppTest

def test_dashboard_and_empty_filters():
    root=Path(__file__).resolve().parents[1]
    app=AppTest.from_file(str(root/'dashboard/app.py'),default_timeout=30).run()
    assert not app.exception
    assert len(app.tabs)==5
    app.sidebar.multiselect[0].set_value([]).run()
    assert not app.exception
    assert len(app.warning)>=2
