import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from app.monitor import SidewalkSafetyMonitor
from app import main


class SidewalkRulesTests(unittest.TestCase):
    def setUp(self):
        self.monitor = SidewalkSafetyMonitor()
        self.camera_id = "sidewalk-front-a01"
        self.clock = patch("app.monitor.time", return_value=1000.0)
        self.now = self.clock.start()
        self.addCleanup(self.clock.stop)

    def detect(self, duration, track="synthetic-1", camera=None):
        return self.monitor.ingest_detection(
            camera or self.camera_id, track, 0.9, [0.3, 0.2, 0.6, 0.8], duration
        )

    def test_threshold_and_duplicate(self):
        self.assertIsNone(self.detect(299.9)["event"])
        self.assertEqual(self.detect(300)["event"]["duration_s"], 300)
        self.now.return_value += 91
        self.assertIsNone(self.detect(400)["event"])
        self.assertEqual(len(self.monitor.events()), 1)

    def test_cooldown_is_per_camera(self):
        self.assertIsNotNone(self.detect(300)["event"])
        self.assertIsNotNone(self.detect(420, camera="sidewalk-service-b02")["event"])
        self.now.return_value += 89
        self.assertIsNone(self.detect(300, "synthetic-2")["event"])
        self.now.return_value += 1
        self.assertIsNotNone(self.detect(301, "synthetic-2")["event"])

    def test_duration_does_not_decrease(self):
        self.detect(90)
        self.assertEqual(self.detect(10)["track"]["elapsed_s"], 90)

    def test_stale_frames(self):
        for camera in self.monitor.camera_ids():
            self.detect(0, camera=camera)
        self.assertEqual(self.monitor.health()["state"], "HEALTHY")
        self.now.return_value += 46
        self.assertEqual(self.monitor.health()["cameras_running"], 0)
        self.assertEqual(self.monitor.health()["state"], "DEGRADED")


class SidewalkAPITests(unittest.TestCase):
    def test_demo_and_snapshot(self):
        with patch.object(main, "monitor", SidewalkSafetyMonitor()), TestClient(main.app) as client:
            response = client.post("/api/demo/sidewalk-dwell")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["event"]["type"], "sidewalk_dwell_time")
            self.assertEqual(len(client.get("/api/sidewalk/events").json()), 1)
            self.assertIn("image/svg+xml", client.get("/api/demo/sidewalk-camera/snapshot.svg").headers["content-type"])

    def test_http_validation_and_missing_camera(self):
        with TestClient(main.app) as client:
            self.assertEqual(client.get("/api/sidewalk/cameras/missing/runtime").status_code, 404)
            payload = {"track_id": "x", "confidence": 0.9, "bbox": [0, 1], "elapsed_s": 1}
            self.assertEqual(client.post("/api/sidewalk/cameras/sidewalk-front-a01/detections", json=payload).status_code, 422)
