import os, sys, pytest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


@pytest.fixture(scope="session")
def R():
    from services import data_service as dsv
    return dsv.get_results()


@pytest.fixture(scope="session")
def dash_app():
    import app as A
    return A.create_app()
