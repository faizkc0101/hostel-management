from email.policy import default

from odoo import fields,models,api
from ast import literal_eval




class WebsiteInherit(models.TransientModel):

    _inherit = 'res.config.settings'

    product_ids = fields.Many2many('product.product')

    # @api.onchange('product_ids')
    # def _onchange_product_ids(self):
    #     products = self.product_ids

    @api.model
    def get_values(self):
        res = super(WebsiteInherit, self).get_values()
        icp_sudo = self.env['ir.config_parameter'].sudo()
        product_ids = icp_sudo.get_param('res.config.settings.product_ids')
        res.update(
            product_ids=[(6, 0, literal_eval(product_ids))] if product_ids else False,
        )

        return res


    def set_values(self):
        res = super(WebsiteInherit, self).set_values()

        self.env['ir.config_parameter'].sudo().set_param(
            'res.config.settings.product_ids',
            self.product_ids.ids)
        return res



    @api.model
    def custom_orm_call_returning(self,name):

        res = super(WebsiteInherit, self).get_values()
        icp_sudo = self.env['ir.config_parameter'].sudo()
        product_ids_param = icp_sudo.get_param(
            'res.config.settings.product_ids')
        res.update(
            product_ids=[(6, 0, literal_eval(product_ids_param))] if product_ids_param else False,
        )


        last_product_list = res.get('product_ids')

        new = last_product_list[0][2]


        if name:
            selected_product = self.env['product.product'].search([('name','=',name)],limit=1)

            for i in list(new):
                if i == selected_product.id:
                    bom = self.env['mrp.bom'].search([('product_tmpl_id', '=', selected_product.product_tmpl_id.id)],limit=1)

                    boms = self.env['mrp.bom.line'].search([('bom_id', '=', bom.id)])
                    # boms_items = boms.mapped('display_name')

                    list_of_records_data = []
                    for rec in boms:
                        rec_data = {
                            'id': rec.id,
                            'display_name': rec.display_name,
                            'product_qty': rec.product_qty,
                        }
                        list_of_records_data.append(rec_data)
                    print(list_of_records_data)

                    return list_of_records_data




class SaleOrderInheritWeb(models.Model):
    _inherit = 'sale.order.line'

    is_select = fields.Boolean()



