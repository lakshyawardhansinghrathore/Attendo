import unittest
from unittest.mock import MagicMock, patch

import numpy as np

from tests.helpers import ensure_supabase_stub

ensure_supabase_stub()

import src.pipelines.face_pipeline as fp  # noqa: E402


class TestFacePipeline(unittest.TestCase):
    def setUp(self):
        fp.get_trained_model.clear()

    def test_get_trained_model_returns_none_when_empty(self):
        with patch.object(fp, "get_all_students", return_value=[]):
            self.assertIsNone(fp.get_trained_model())

        with patch.object(fp, "get_all_students", return_value=[{"student_id": 1, "face_embedding": None}]):
            fp.get_trained_model.clear()
            self.assertIsNone(fp.get_trained_model())

    def test_predict_attendance_thresholding_single_student(self):
        students = [{"student_id": 7, "face_embedding": [0.0] * 128}]
        # Distance for [0.01]*128 is sqrt(128 * 0.0001) ~= 0.113 <= 0.6
        # Distance for [0.1]*128 is sqrt(128 * 0.01) ~= 1.131 > 0.6
        mock_encodings = [np.full(128, 0.01), np.full(128, 0.1)]

        with patch.object(fp, "get_all_students", return_value=students):
            with patch.object(fp, "get_face_embeddings", return_value=mock_encodings):
                self.assertTrue(fp.train_classifier())
                detected, all_ids, num_faces = fp.predict_attendance(None)

        self.assertEqual(detected, {7: True})
        self.assertEqual(all_ids, [7])
        self.assertEqual(num_faces, 2)

    def test_predict_attendance_nearest_neighbor_multiple_students(self):
        students = [
            {"student_id": 1, "face_embedding": [0.0] * 128},
            {"student_id": 2, "face_embedding": [1.0] * 128},
        ]
        # Close to student 2 (dist ~= 0.113 <= 0.6)
        mock_encodings = [np.full(128, 0.99)]

        with patch.object(fp, "get_all_students", return_value=students):
            with patch.object(fp, "get_face_embeddings", return_value=mock_encodings):
                fp.get_trained_model.clear()
                detected, all_ids, num_faces = fp.predict_attendance(None)

        self.assertEqual(detected, {2: True})
        self.assertEqual(all_ids, [1, 2])
        self.assertEqual(num_faces, 1)

    def test_train_classifier_only_clears_model_cache(self):
        mock_get_model = MagicMock(return_value={"X": np.zeros((1, 128)), "y": [1]})
        with patch.object(fp, "get_trained_model", mock_get_model):
            with patch.object(fp.st.cache_resource, "clear") as mock_global_clear:
                self.assertTrue(fp.train_classifier())
        mock_get_model.clear.assert_called_once()
        mock_get_model.assert_called_once()
        mock_global_clear.assert_not_called()
