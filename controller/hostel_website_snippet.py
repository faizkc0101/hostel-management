from odoo import http
from odoo.http import request
from werkzeug.utils import redirect



class RoomWebsite(http.Controller):
    # @http.route('/latest/rooms', type='json', auth='public', website=True)
    # def latest_rooms(self):
    #      rooms = request.env['your.room.model'].sudo().search([], order='create_date desc', limit=4)
    #      return [{'id': rooms.id, 'name': rooms.name,  'image': rooms.image_1920}]
    #
    #

    @http.route(['/latest/<string:room>/'], type='http', auth="user", website=True)
    def latest_room_view(self,room):

        room_view = request.env['hostel.room'].search([('number' ,'=', room)],limit=1)
        student = request.env['hostel.student'].search([('room_id','=',room_view.id)])
        facilities= request.env['hostel.facilities'].search([('id','=',room_view.facilities_ids.ids)])

        return request.render("hostel_management.latest_room_single_view",  {'room_view':room_view,'student':student,'facilities':facilities})




