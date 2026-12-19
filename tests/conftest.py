import io
import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from placeprobe.app import create_app
from placeprobe.config import Settings

SAMPLE_REPLY = {
    "summary": "A river embankment with a large clock tower; likely central London.",
    "locations": [
        {
            "name": "Westminster, London",
            "country": "United Kingdom",
            "lat": 51.5007,
            "lng": -0.1246,
            "confidence": 0.8,
            "reasoning": "Gothic revival clock tower next to a river bridge.",
        },
        {"name": "Somewhere else", "confidence": 120, "lat": "bad", "lng": None},
    ],
    "landmarks": [{"name": "Elizabeth Tower", "confidence": 0.75}],
    "clues": ["Gothic clock tower", "left-hand traffic"],
    "time_of_day": "afternoon",
    "season": None,
    "caveats": "Replica towers exist.",
    "web_matches": [{"url": "https://made-up.example/should-be-dropped"}],
}


class FakeCompletions:
    def __init__(self, reply):
        self.reply = reply
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if isinstance(self.reply, Exception):
            raise self.reply
        content = self.reply if isinstance(self.reply, str) else json.dumps(self.reply)
        message = SimpleNamespace(content=content)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


class FakeClient:
    def __init__(self, reply=None):
        self.chat = SimpleNamespace(completions=FakeCompletions(reply or SAMPLE_REPLY))

    @property
    def calls(self):
        return self.chat.completions.calls


def make_settings(tmp_path, **overrides):
    values = {
        "OPENAI_API_KEY": "test-key",
        "PLACEPROBE_DATA_DIR": tmp_path / "data",
    }
    values.update(overrides)
    return Settings(_env_file=None, **values)


def jpeg_with_gps() -> bytes:
    img = Image.new("RGB", (64, 48), (120, 160, 200))
    exif = Image.Exif()
    exif[0x010F] = "TestCam"  # Make
    gps = {1: "N", 2: (51.0, 30.0, 0.0), 3: "W", 4: (0.0, 7.0, 0.0)}
    exif[0x8825] = gps  # GPSInfo
    buf = io.BytesIO()
    img.save(buf, format="JPEG", exif=exif.tobytes())
    return buf.getvalue()


@pytest.fixture
def fake_client():
    return FakeClient()


@pytest.fixture
def settings(tmp_path):
    return make_settings(tmp_path)


@pytest.fixture
def client(settings, fake_client):
    app = create_app(settings, client=fake_client)
    with TestClient(app) as c:
        yield c
