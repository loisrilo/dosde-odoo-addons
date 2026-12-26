# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl).

import base64

from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase


class TestMusicTrack(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.artist = cls.env["music.artist"].create({"name": "Test Artist"})

    def _create_track(self, name, with_file=True):
        return self.env["music.track"].create(
            {
                "name": name,
                "artist_id": self.artist.id,
                "file": with_file and base64.b64encode(b"fake mp3 content"),
            }
        )

    def test_compute_filename(self):
        track = self.env["music.track"].create(
            {"name": "Test Track", "artist_id": self.artist.id}
        )
        self.assertEqual(track.filename, "Test Artist - Test Track.mp3")

    def test_action_music_zip_download(self):
        track = self._create_track("Test Track")
        action = track.action_music_zip_download()
        self.assertEqual(action["type"], "ir.actions.act_url")
        self.assertIn(str(track.id), action["url"])

    def test_action_music_zip_download_some_missing(self):
        track = self._create_track("With File")
        missing = self._create_track("Without File", with_file=False)
        action = (track | missing).action_music_zip_download()
        self.assertEqual(action["tag"], "display_notification")
        params = action["params"]
        self.assertEqual(params["type"], "warning")
        self.assertTrue(params["sticky"])
        self.assertIn("Without File", params["message"])
        self.assertNotIn("With File", params["message"])
        self.assertEqual(params["next"]["type"], "ir.actions.act_url")
        self.assertIn(str(track.id), params["next"]["url"])

    def test_action_music_zip_download_many_missing(self):
        tracks = self._create_track("With File")
        for number in range(11):
            tracks |= self._create_track(f"Missing {number:02}", with_file=False)
        message = tracks.action_music_zip_download()["params"]["message"]
        self.assertIn("(11)", message)
        self.assertIn("Missing 09, ...", message)
        self.assertNotIn("Missing 10", message)

    def test_action_music_zip_download_all_missing(self):
        track = self._create_track("Without File", with_file=False)
        with self.assertRaisesRegex(UserError, "None of the selected tracks"):
            track.action_music_zip_download()
