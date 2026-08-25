# Copyright (C) 2021 Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    # Odoo 19.0 dropped the Manufacturing Order analytic fields from
    # ``mrp_account`` (only Work Centers keep an analytic distribution),
    # so the Analytic Account to post to is carried by this module.
    analytic_account_ids = fields.Many2many(
        "account.analytic.account",
        string="Analytic Accounts",
        copy=True,
    )
