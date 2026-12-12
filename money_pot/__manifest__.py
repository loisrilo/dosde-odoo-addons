# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Money Pot",
    "summary": "Money Pot to share expenses.",
    "version": "18.0.1.0.0",
    "category": "Uncategorized",
    "website": "https://github.com/loisrilo/dosde-odoo-addons",
    "author": "Lois Rilo",
    "license": "AGPL-3",
    "installable": True,
    "depends": [
        "base",
    ],
    "data": [
        "security/money_pot_security.xml",
        "security/ir.model.access.csv",
        "views/money_pot_view.xml",
        "views/money_item_view.xml",
        "views/money_item_tag_views.xml",
    ],
}
