# -*- coding: utf-8 -*-
from odoo import fields, models,api
from odoo.exceptions import ValidationError
import json
from odoo.tools import json_default
import io
import xlsxwriter
import base64

class StudentReport(models.TransientModel):
    _name = 'student.report'
    _description = 'student report'

    room_id = fields.Many2many('hostel.room')
    student_id = fields.Many2many('hostel.student')


    #student report action button from wizard view  its collect data from form and save in to data  and send to report action
    def student_report(self):
        data = {
            'room_id': self.room_id.ids,
            'student_id': self.student_id.ids,
        }
        print('data',data)

        return self.env.ref('hostel_management.action_report_Pdf_student').report_action(self, data=data)

    #student xlsx report from wizard view collect and save data and returning to report action
    def  student_report_xlsx(self):
        print('student_report_xlsx')
        print(self.room_id,self.student_id)
        if self.room_id.ids==[] and self.student_id.ids==[]:
            print('student xlsx')
            raise ValidationError('Validation error message')

        data = {
            'model_id': self.id,
            'room_id': self.room_id.ids,
            'student_id': self.student_id.ids
        }
        print(data)
        return {
            'type': 'ir.actions.report',
            'data': {'model': 'student.report',
                     'options': json.dumps(data, default=json_default),
                     'output_format': 'xlsx',
                     'report_name': 'student Excel Report',
                     },
            'report_type': 'xlsx',
        }

    #xlsx last stage make sheet this function call from controller  main.py  fetch data fro database and add to sheet
    def get_xlsx_report(self, data, response):
            print('get ',data)
            company = self.env.company.name
            street = self.env.company.street
            email = self.env.company.email
            phone = self.env.company.phone
            country = self.env.company.country_id.name
            state = self.env.company.state_id.name

            room_id = data['room_id']
            student_id = data['student_id']

            result = []

            if room_id == [] and student_id == []:
                print('notttt')
                raise ValidationError('Validation error message')

            if room_id == [] and student_id != []:
                print('room_id == []:')
                query = """

                                                           SELECT
                                                                   hs.id as id,
                                                                   hs.name as name,
                                                                   hs.invoice_status as status,
                                                                   hr.number as number,
                                                                   hs.monthly_amount as amount,
                                                                   ss.total as total,
                                                                   ss.payment_state as status
                                                           FROM hostel_student hs
                                                           JOIN hostel_room hr ON hs.room_id = hr.id
                                                           LEFT JOIN (
                                                                   SELECT
                                                                       student_ids,payment_state,
                                                                       SUM(amount_total) AS total
                                                                   FROM
                                                                       account_move
                                                                   where payment_state ='not_paid'

                                                                    GROUP BY
                                                                       student_ids,
                                                                       payment_state
                                                               ) ss ON hs.id = ss.student_ids
                                                            WHERE hs.id = ANY(%s)
                                                           """
                self.env.cr.execute(query, (student_id,))
                result = self.env.cr.dictfetchall()
                print('result', result)

            if student_id == [] and room_id != []:
                print('student_id == []:')
                query = """
                                                            SELECT
                                                                    hs.id as id,
                                                                    hs.name as name,
                                                                    hs.invoice_status as status,
                                                                    hr.number as number,
                                                                    hs.monthly_amount as amount,
                                                                    ss.total as total,
                                                                    ss.payment_state as status
                                                            FROM hostel_student hs
                                                            JOIN hostel_room hr ON hs.room_id = hr.id
                                                            LEFT JOIN (
                                                                    SELECT
                                                                        student_ids,payment_state,
                                                                        SUM(amount_total) AS total
                                                                    FROM
                                                                        account_move
                                                                    where payment_state ='not_paid'

                                                                    GROUP BY
                                                                        student_ids,
                                                                        payment_state
                                                                ) ss ON hs.id = ss.student_ids
                                                             WHERE hr.id = ANY(%s)
                                                            """
                self.env.cr.execute(query, (room_id,))
                result = self.env.cr.dictfetchall()
                print('result', result)

            if student_id and room_id:
                print('student_id and room_id:')
                query = """
                                                             SELECT
                                                                        hs.id as id,
                                                                        hs.name as name,
                                                                        hs.invoice_status as status,
                                                                        hr.number as number,
                                                                        hs.monthly_amount as amount,
                                                                        ss.total as total,
                                                                        ss.payment_state as status
                                                                FROM hostel_student hs
                                                                JOIN hostel_room hr ON hs.room_id = hr.id
                                                                LEFT JOIN (
                                                                        SELECT
                                                                            student_ids,payment_state,
                                                                            SUM(amount_total) AS total
                                                                        FROM
                                                                            account_move
                                                                        where payment_state ='not_paid'

                                                                        GROUP BY
                                                                            student_ids,
                                                                            payment_state
                                                                    ) ss ON hs.id = ss.student_ids
                                                                 WHERE hs.id = ANY(%s) or hr.id = ANY(%s)
                                                                """
                self.env.cr.execute(query, (student_id, room_id))
                result = self.env.cr.dictfetchall()
                print('result', result)

            print('----------------------')

            if result != []:
                for i in result:
                    if i['total'] == None:
                        i['total'] = 0
                    if i['status'] == 'not_paid':
                        i['status'] = 'Not Paid'

                    else:
                        i['status'] = 'Paid'


            output = io.BytesIO()
            workbook = xlsxwriter.Workbook(output, {'in_memory': True})
            sheet = workbook.add_worksheet()

            head = workbook.add_format({'align': 'center', 'font_size': 16, 'border': 2,'bg_color':'red'})
            col_head = workbook.add_format({'align': 'center', 'font_size': 11, 'border': 2,'bg_color':'red'})
            txt = workbook.add_format({'align': 'center', 'font_size': 9, 'border': 1})

            company_d = f"""
            {company}
             {country}
             {state}
             {street}
             {email}
             {phone}

            """
            print('------------------------------')
            name_flag=False
            number_flag= False
            for i in result:
                if i['name'] == result[0]['name']:
                    print('yes your right')
                    name_flag +=1

                if i['number'] == result[0]['number']:
                    number_flag +=1

            if len(result)== name_flag:
                name_flag = 'yes'
            if len(result)== number_flag:
                number_flag = 'yes'



            print('------------------------------')
            print(name_flag,'name')
            print(number_flag,'numb')
            sheet.merge_range('A1:H3', 'STUDENT EXCEL REPORT', head)
            sheet.merge_range('M4:P11', company_d, txt)



            if name_flag == 'yes':
                sheet.merge_range('A10:B10',f'Name: {result[0]['name']}')
            if number_flag == 'yes':
                sheet.merge_range('A11:B11',f'Room: {result[0]['number']}')



            sheet.merge_range(f'A12:B13', 'SL NO:', col_head)
            sheet.merge_range(f'C12:D13', 'Pending Amount', col_head)
            sheet.merge_range(f'E12:F13', 'Invoice status', col_head)

            company = self.env.company
            if company.logo:
                image_data = base64.b64decode(company.logo)
                image_stream = io.BytesIO(image_data)
                sheet.insert_image('M4:', 'logo.png',
                                   {'image_data': image_stream, 'x_scale': 0.3, 'y_scale': 0.3})

            if name_flag != 'yes':
                sheet.merge_range(f'G12:H13', 'Name', col_head)
            if number_flag != 'yes':
                sheet.merge_range(f'I12:J13', 'Room', col_head)

            num = 1
            for i, data in enumerate(result, start=14):
                sheet.merge_range(f'A{i}:B{i}', num,txt)
                sheet.merge_range(f'C{i}:D{i}', data['amount'], txt)
                sheet.merge_range(f'E{i}:F{i}', data['status'], txt)
                if name_flag != 'yes':
                   sheet.merge_range(f'G{i}:H{i}', data['name'], txt)
                if number_flag != 'yes':
                   sheet.merge_range(f'I{i}:J{i}', data['number'], txt)
                num += 1

            workbook.close()
            output.seek(0)
            response.stream.write(output.read())

#abstract pdf template  data fetch based on condition and delever to pdf
class ReportPdfWizard(models.AbstractModel):
        _name = 'report.hostel_management.student_report_card_id'
        _description = 'PDF Report with  filters'

        def _get_report_values(self, docids, data=None):
            print('abstract')
            room_id = data.get('room_id', [])
            student_id = data.get('student_id', [])

            result = []

            if room_id == [] and student_id == []:
                print('notttt')
                raise ValidationError('Validation error message')


            if room_id == [] and student_id != []:
                print('room_id == []:')
                query = """

                                               SELECT
                                                       hs.id as id,
                                                       hs.name as name,
                                                       hs.invoice_status as status,
                                                       hr.number as number,
                                                       hs.monthly_amount as amount,
                                                       ss.total as total,
                                                       ss.payment_state as status
                                               FROM hostel_student hs
                                               JOIN hostel_room hr ON hs.room_id = hr.id
                                               LEFT JOIN (
                                                       SELECT
                                                           student_ids,payment_state,
                                                           SUM(amount_total) AS total
                                                       FROM
                                                           account_move
                                                       where payment_state ='not_paid'

                                                        GROUP BY
                                                           student_ids,
                                                           payment_state
                                                   ) ss ON hs.id = ss.student_ids
                                                WHERE hs.id = ANY(%s)
                                               """
                self.env.cr.execute(query, (student_id,))
                result = self.env.cr.dictfetchall()
                print('result', result)

            if student_id == [] and room_id != []:
                print('student_id == []:')
                query = """
                                                SELECT
                                                        hs.id as id,
                                                        hs.name as name,
                                                        hs.invoice_status as status,
                                                        hr.number as number,
                                                        hs.monthly_amount as amount,
                                                        ss.total as total,
                                                        ss.payment_state as status
                                                FROM hostel_student hs
                                                JOIN hostel_room hr ON hs.room_id = hr.id
                                                LEFT JOIN (
                                                        SELECT
                                                            student_ids,payment_state,
                                                            SUM(amount_total) AS total
                                                        FROM
                                                            account_move
                                                        where payment_state ='not_paid'

                                                        GROUP BY
                                                            student_ids,
                                                            payment_state
                                                    ) ss ON hs.id = ss.student_ids
                                                 WHERE hr.id = ANY(%s)
                                                """

                self.env.cr.execute(query, (room_id,))
                print('dow')
                result = self.env.cr.dictfetchall()
                print('result', result)

            if student_id and room_id:
                print('student_id and room_id:')
                query = """
                                                 SELECT
                                                            hs.id as id,
                                                            hs.name as name,
                                                            hs.invoice_status as status,
                                                            hr.number as number,
                                                            hs.monthly_amount as amount,
                                                            ss.total as total,
                                                            ss.payment_state as status
                                                    FROM hostel_student hs
                                                    JOIN hostel_room hr ON hs.room_id = hr.id
                                                    LEFT JOIN (
                                                            SELECT
                                                                student_ids,payment_state,
                                                                SUM(amount_total) AS total
                                                            FROM
                                                                account_move
                                                            where payment_state ='not_paid'

                                                            GROUP BY
                                                                student_ids,
                                                                payment_state
                                                        ) ss ON hs.id = ss.student_ids
                                                     WHERE hs.id = ANY(%s) or hr.id = ANY(%s)
                                                    """
                self.env.cr.execute(query, (student_id, room_id))
                result = self.env.cr.dictfetchall()
                print('result', result)

            print('----------------------')

            if result != []:
                for i in result:
                    if i['total'] == None:
                        i['total'] = 0
                    if i['status'] == 'not_paid':
                        i['status'] = 'Not Paid'

                    else:
                        i['status'] = 'Paid'

            return {
                'doc_ids': docids,
                'doc_model': 'student.report',
                'data': data,
                'records': result,
            }



