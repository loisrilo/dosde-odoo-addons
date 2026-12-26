# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl).

import zipfile
from io import BytesIO

from odoo import api, fields, models
from odoo.exceptions import UserError


class MusicTrack(models.Model):
    _name = "music.track"
    _description = "Music Track"

    name = fields.Char(
        string="Title",
        required=True,
    )
    artist_id = fields.Many2one(
        comodel_name="music.artist",
        required=True,
        ondelete="restrict",
    )
    album_id = fields.Many2one(
        comodel_name="music.album",
        ondelete="restrict",
    )
    year = fields.Integer()
    genre_id = fields.Many2one(
        comodel_name="music.genre",
        ondelete="restrict",
    )
    file = fields.Binary(attachment=True, copy=False)
    filename = fields.Char(
        compute="_compute_filename", readonly=True, store=True, size=256
    )

    @api.depends("name", "artist_id")
    def _compute_filename(self):
        for rec in self:
            if not rec.name or not rec.artist_id:
                continue
            rec.filename = f"{rec.artist_id.name} - {rec.name}.mp3"

    def action_music_zip_download(self):
        missing = self.search([("id", "in", self.ids), ("file", "=", False)])
        if missing == self:
            raise UserError(self.env._("None of the selected tracks has a file."))
        ids = ",".join(map(str, self.ids))
        download_action = {
            "type": "ir.actions.act_url",
            "url": f"/web/music_track/download_zip?ids={ids}",
            "target": "self",
        }
        if not missing:
            return download_action
        names = ", ".join(missing[:10].mapped("name"))
        if len(missing) > 10:
            names += ", ..."
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "type": "warning",
                "sticky": True,
                "title": self.env._("Incomplete ZIP"),
                "message": self.env._(
                    "Tracks without file, not included in the ZIP (%(count)s): "
                    "%(names)s",
                    count=len(missing),
                    names=names,
                ),
                "next": download_action,
            },
        }

    def _create_temp_zip(self):
        zip_buffer = BytesIO()
        domain = [
            ("res_model", "=", self._name),
            ("res_field", "=", "file"),
            ("res_id", "in", self.ids),
        ]
        attachments = self.env["ir.attachment"].sudo().search(domain)

        with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zip_file:
            for rec in self:
                attachment = attachments.filtered(
                    lambda a, rec_id=rec.id: a.res_id == rec_id
                )
                content = attachment.raw
                if content:
                    zip_file.writestr(rec.filename, content)
            zip_buffer.seek(0)
            zip_file.close()
        return zip_buffer if zip_file.namelist() else None
