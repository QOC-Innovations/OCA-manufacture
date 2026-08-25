# Copyright (C) 2021 Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).


from odoo import api, models


class StockMove(models.Model):
    _inherit = "stock.move"

    def _prepare_mrp_raw_material_analytic_line(self):
        """
        Prepare additional values for Analytic Items created.
        """
        self.ensure_one()
        move = self
        mrp_order = move.raw_material_production_id
        return {
            "date": move.date,
            "name": f"{mrp_order.name} / {move.product_id.display_name}",
            "ref": mrp_order.name,
            "account_id": mrp_order.analytic_account_ids[:1].id,
            "manufacturing_order_id": mrp_order.id,
            "company_id": mrp_order.company_id.id,
            "stock_move_id": move.id,
            "product_id": move.product_id.id,
            "unit_amount": move.quantity,
        }

    def generate_mrp_raw_analytic_line(self):
        """
        Generate Analytic Lines.
        One Analytic Item for each Stock Move line.
        If the Stock Move is updated, the existing Analytic Item is updated.
        """
        AnalyticLine = self.env["account.analytic.line"].sudo()
        existing_items = AnalyticLine.search([("stock_move_id", "in", self.ids)])
        for move in self:
            if not move.raw_material_production_id.analytic_account_ids:
                continue
            line_vals = move._prepare_mrp_raw_material_analytic_line()
            if move in existing_items.mapped("stock_move_id"):
                analytic_line = existing_items.filtered(
                    lambda x, move=move: x.stock_move_id == move
                )
                analytic_line.write(line_vals)
                analytic_line.on_change_unit_amount()
            elif line_vals.get("unit_amount"):
                analytic_line = AnalyticLine.create(line_vals)
                analytic_line.on_change_unit_amount()

    def write(self, vals):
        """When material is consumed, generate Analytic Items"""
        res = super().write(vals)
        if vals.get("quantity") or vals.get("picked"):
            self.filtered("picked").generate_mrp_raw_analytic_line()
        return res

    @api.model_create_multi
    def create(self, vals_list):
        res = super().create(vals_list)
        sm_picked = res.filtered(lambda move: move.picked and move.quantity)
        sm_picked.generate_mrp_raw_analytic_line()
        return res


class StockMoveLine(models.Model):
    _inherit = "stock.move.line"

    def write(self, vals):
        res = super().write(vals)
        if vals.get("quantity") or vals.get("picked"):
            self.move_id.filtered("picked").generate_mrp_raw_analytic_line()
        return res

    @api.model_create_multi
    def create(self, vals_list):
        res = super().create(vals_list)
        sml_picked = res.filtered(lambda line: line.picked and line.quantity)
        sml_picked.move_id.generate_mrp_raw_analytic_line()
        return res
