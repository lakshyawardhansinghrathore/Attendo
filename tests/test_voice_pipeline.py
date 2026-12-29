import unittest

from tests.helpers import ensure_supabase_stub

ensure_supabase_stub()

import src.pipelines.voice_pipeline as vp  # noqa: E402


class TestVoicePipeline(unittest.TestCase):
    def test_identify_speaker_uses_normalized_cosine_similarity(self):
        candidates = {
            1: [5.0, 0.0],
            2: [0.0, 3.0],
        }
        sid, score = vp.identify_speaker([2.0, 0.0], candidates, threshold=0.65)
        self.assertEqual(sid, 1)
        self.assertAlmostEqual(score, 1.0, places=5)

    def test_identify_speaker_respects_threshold(self):
        candidates = {1: [1.0, 0.0]}
        sid, score = vp.identify_speaker([0.5, 0.8660254], candidates, threshold=0.65)
        self.assertIsNone(sid)
        self.assertLess(score, 0.65)

    def test_identify_speaker_handles_empty_and_zero_vectors(self):
        self.assertEqual(vp.identify_speaker(None, {1: [1.0, 0.0]}), (None, 0.0))
        self.assertEqual(vp.identify_speaker([1.0, 0.0], {}), (None, 0.0))
        self.assertEqual(vp.identify_speaker([0.0, 0.0], {1: [1.0, 0.0]}), (None, 0.0))
        sid, score = vp.identify_speaker([1.0, 0.0], {1: [0.0, 0.0]})
        self.assertIsNone(sid)
        self.assertEqual(score, -1.0)
