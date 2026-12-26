# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl).

import base64
import zipfile
from io import BytesIO

from odoo.tests.common import HttpCase, tagged


@tagged("-at_install", "post_install")
class TestMusicTrackController(HttpCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        artist = cls.env["music.artist"].create({"name": "Test Artist"})
        cls.track, cls.track_2, cls.track_no_file = cls.env["music.track"].create(
            [
                {
                    "name": "Test Track",
                    "artist_id": artist.id,
                    "file": base64.b64encode(b"fake mp3 content"),
                },
                {
                    "name": "Test Track 2",
                    "artist_id": artist.id,
                    "file": base64.b64encode(b"other mp3 content"),
                },
                {"name": "No File", "artist_id": artist.id},
            ]
        )

    def _download(self, tracks):
        self.authenticate("admin", "admin")
        ids = ",".join(map(str, tracks.ids))
        return self.url_open(f"/web/music_track/download_zip?ids={ids}")

    def _assert_zip(self, response, expected):
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get("Content-Type"), "application/zip")
        with zipfile.ZipFile(BytesIO(response.content)) as zip_file:
            content = {name: zip_file.read(name) for name in zip_file.namelist()}
        self.assertEqual(content, expected)

    def test_download_zip(self):
        self._assert_zip(
            self._download(self.track | self.track_2),
            {
                "Test Artist - Test Track.mp3": b"fake mp3 content",
                "Test Artist - Test Track 2.mp3": b"other mp3 content",
            },
        )

    def test_download_zip_some_missing(self):
        self._assert_zip(
            self._download(self.track | self.track_no_file),
            {"Test Artist - Test Track.mp3": b"fake mp3 content"},
        )

    def test_download_zip_all_missing(self):
        response = self._download(self.track_no_file)
        self.assertEqual(response.status_code, 404)

    def test_download_zip_no_ids(self):
        response = self._download(self.env["music.track"])
        self.assertEqual(response.status_code, 404)
