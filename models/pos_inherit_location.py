from ast import literal_eval
from odoo import api, fields, models, Command

#inherit res config settings add location fields into settings in pos
class PosInheritLocation(models.TransientModel):
    _inherit = 'res.config.settings'


    location_ids = fields.Many2many('stock.location')

    def set_values(self):
        res = super(PosInheritLocation,self).set_values()
        self.env['ir.config_parameter'].sudo().set_param(
            'res.config.settings.location_ids',self.location_ids.ids)
        return res

    def  get_values(self):
        res = super(PosInheritLocation,self).get_values()
        icp_sudo = self.env['ir.config_parameter'].sudo()
        location_ids = icp_sudo.get_param('res.config.settings.location_ids')
        res.update(location_ids= [Command.set(literal_eval(location_ids))] )
        return res



