import os
from dotenv import load_dotenv

# Switch to the test database BEFORE importing the app
load_dotenv()
server = os.environ["DATABASE_URL"].rsplit("/", 1)[0]
os.environ["DATABASE_URL"] = server + "/watch_companion_test"

import pytest
from fastapi.testclient import TestClient
from database import Base, engine
from main import app


@pytest.fixture
def client():
    # Safety check: never empty the real database
    assert engine.url.database == "watch_companion_test"
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    return TestClient(app)
