import json
from odoo import http
from odoo.http import content_disposition
from odoo.tools import html_escape
from odoo.http import request
from ast import literal_eval


from odoo.addons.website_sale.controllers.main import WebsiteSale

class CustomCartController(WebsiteSale):

   def cart(self, **post):
       print('cart contro')
       res = super().cart(**post)
       print(res)


       order = request.website.sale_get_order()

       icp_sudo = request.env['ir.config_parameter'].sudo()
       print(icp_sudo)
       product_ids_param = icp_sudo.get_param(
           'res.config.settings.product_ids')
       product_id_list = literal_eval(product_ids_param)
       print(product_id_list)
       # for pro in list(product_id_list):
       #     print(type(pro))


       modified_order_lines = []
       for line in order.order_line:
           print(line.product_id)
           for pro in list(product_id_list):
               if line.product_id.id == pro:
                   print('a')
                   modified_order_lines.append({
                       'product_id': line.product_id,
                       'product_uom_qty': line.product_uom_qty,
                       'price_unit': line.price_unit,
                       'price_subtotal': line.price_subtotal,
                       'is_select': True
                   })
               else:
                   print('b')

                   modified_order_lines.append({
                       'product_id': line.product_id,
                       'product_uom_qty': line.product_uom_qty,
                       'price_unit': line.price_unit,
                       'price_subtotal': line.price_subtotal,
                       'is_select': False
                   })

               print('===============')




       res.qcontext['order_lines'] = modified_order_lines
       print(res)
       print(res.qcontext['order_lines'])




       #
       #
       # if order and order.order_line:
       #     print("Cart Items:")
       #     for line in order.order_line:
       #         print(f"- Product: {line.product_id.name}, Quantity: {line.product_uom_qty}, Price: {line.price_unit}")
       # else:
       #     print("Cart is empty or order not found.")

       return res






#webiste controller handling http routeing and data
class WebsiteForm(http.Controller):

    #template rendering
    @http.route(['/student'], type='http', auth="user", website=True)
    def student_form(self, **kwargs):
        print('st')
        room = request.env['hostel.room'].search(['|', ('state', '=', 'empty'), ('state', '=', 'partial')])
        country = request.env['res.country'].search([])
        return request.render("hostel_management.online_student_form",    {'room': room, 'country': country})

    #form submitting and fetch data and create new record render new thanks page
    # @http.route(['/create/student-thanks'],type='http', auth="user", website=True)
    # def student_create(self, **kwargs):
    #     data ={
    #         'name':kwargs.get('name'),
    #         'dob':kwargs.get('dob'),
    #         'email': kwargs.get('email'),
    #         'room_id':kwargs.get('room_id'),
    #         'country_id':kwargs.get('country_id'),
    #         'state_id':kwargs.get('state_id'),
    #         'city':kwargs.get('city'),
    #         'street_1':kwargs.get('street_1'),
    #         'street_2':kwargs.get('street_2'),
    #         'zip_code':kwargs.get('zip_code'),
    #         'age':kwargs.get('age'),
    #     }
    #     state = request.env['res.country.state'].search([('name','=',data['state_id'])]).id
    #     data['state_id'] = state
    #     # request.env['hostel.student'].create(data)
    #     return request.render('hostel_management.student_thanks')
    @http.route(['/create/student-thanks'], auth="user", website=True)
    def student_create(self, **kwargs):
        print('button')
        data = {
            'name': kwargs.get('name'),
            'dob': kwargs.get('dob'),
            'email': kwargs.get('email'),
            'room_id': kwargs.get('room_id'),
            'country_id': kwargs.get('country_id'),
            'state_id': kwargs.get('state_id'),
            'city': kwargs.get('city'),
            'street_1': kwargs.get('street_1'),
            'street_2': kwargs.get('street_2'),
            'zip_code': kwargs.get('zip_code'),
            'age': kwargs.get('age'),
        }
        state = request.env['res.country.state'].search([('name', '=', data['state_id'])]).id
        data['state_id'] = state
        # request.env['hostel.student'].create(data)
        return request.render("hostel_management.student_thanks_page_signup", {})



#contoller for xlsx report responding js file
class XLSXReportController(http.Controller):

    @http.route('/xlsx_reports', type='http', auth='user', csrf=False)
    def get_report_xlsx(self, model, options, output_format, report_name, token='ads'):
        session_unique_id = request.session.uid
        report_object = request.env[model].with_user(session_unique_id)
        options = json.loads(options)
        try:
            if output_format == 'xlsx' and report_name == 'student Excel Report':
                response = request.make_response(
                    None,
                    headers=[('Content-Type', 'application/vnd.ms-excel'), (
                        'Content-Disposition',
                        content_disposition(f"{report_name}.xlsx"))
                             ]
                )
                report_object.get_xlsx_report(options, response)
                response.set_cookie('fileToken', token)
                return response

            elif output_format == 'xlsx' and report_name == 'hostel leave request report':
                response = request.make_response(
                    None,
                    headers=[('Content-Type', 'application/vnd.ms-excel'), (
                        'Content-Disposition',
                        content_disposition(f"{report_name}.xlsx"))
                             ]
                )
                report_object.get_xlsx_report_leave(options, response)
                response.set_cookie('fileToken', token)
                return response

        except Exception:
            error = {
                'code': 200,
                'message': 'Odoo Server Error',
            }
            return request.make_response(html_escape(json.dumps(error)))
