# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.addons.base.tests.common import BaseCommon


class TestMoneyItem(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Models
        cls.MoneyItem = cls.env["money.item"]
        # Instances
        cls.pot = cls.env["money.pot"].create({"name": "Test Pot"})
        cls.items = cls.MoneyItem.create(
            [
                {"pot_id": cls.pot.id, "date": "2026-01-10", "amount": 1},
                {"pot_id": cls.pot.id, "date": "2026-03-05", "amount": 2},
                {"pot_id": cls.pot.id, "date": "2026-02-20", "amount": 3},
                {"pot_id": cls.pot.id, "date": "2026-03-05", "amount": 4},
            ]
        )

    def test_order_by_date_desc(self):
        items = self.MoneyItem.search([("pot_id", "=", self.pot.id)])
        self.assertEqual(items.mapped("amount"), [4, 2, 3, 1])
