# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class MoneyItemTag(models.Model):
    _name = "money.item.tag"
    _description = "Money Item Tag"
    _order = "name, id"

    name = fields.Char(required=True)
    color = fields.Integer()

    _sql_constraints = [
        ("name_uniq", "unique (name)", "Tag name already exists"),
    ]
