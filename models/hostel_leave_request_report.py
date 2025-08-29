# -*- coding: utf-8 -*-
import json

from odoo import fields, models, api
from odoo.exceptions import ValidationError
from odoo.tools import json_default
import io
import xlsxwriter


class HostelLeaveRequestReport(models.TransientModel):
    _name = 'hostel.leave.request.report'

    room_ids = fields.Many2many('hostel.room')
    student_ids = fields.Many2many('hostel.student')
    start_date = fields.Date()
    arrival_date = fields.Date()

    def print_report(self):
        if self.student_ids.ids ==[] and self.room_ids.ids ==[] and self.start_date == False and self.arrival_date== False:
            raise ValidationError('Validation error message')



        data = {
            'room_ids': self.room_ids.ids,
            'student_ids': self.student_ids.ids,
            'start_date': self.start_date,
            'arrival_date': self.arrival_date
        }
        print(data)
        return self.env.ref('hostel_management.action_report_leave_request').report_action(self, data=data)

    def print_report_xlsx(self):
        print('xlsx')
        if self.student_ids.ids ==[] and self.room_ids.ids ==[] and self.start_date == False and self.arrival_date== False:
            raise ValidationError('Validation error message')
        data = {
            'model_id':self.id,
            'room_id':self.room_ids.ids,
            'student_ids': self.student_ids.ids,
            'start_date':self.start_date,
            'arrival_date':self.arrival_date
        }
        print('leave')
        return {
            'type':'ir.actions.report',
            'data':{
                'model':'hostel.leave.request.report',
                'options':json.dumps(data,default=json_default),
                'output_format':'xlsx',
                'report_name':'hostel leave request report'
            },
            'report_type':'xlsx',
        }

    def get_xlsx_report_leave(self, data, response):
        print('get_xlsx_report_leave')

        room_ids = data['room_id']
        student_ids = data['student_ids']
        start_date = data['start_date']
        arrival_date = data['arrival_date']


        # without date student and room
        if start_date or arrival_date == False:
            print('start_date or arrival_date')

            if student_ids == [] and room_ids != []:
                print('student_ids == []')
                query = """
                                     select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                                    join hostel_student hs on  hs.id = hostel_leave.student_id
                                    join hostel_room hr on hr.id = hs.room_id
                                    where hr.id = ANY(%s)  
                                                             """
                self.env.cr.execute(query, (room_ids,))
                result = self.env.cr.dictfetchall()
                print('result', result)
            elif room_ids == [] and student_ids != []:
                print('room_ids == []')
                query = """
                                  select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                                 join hostel_student hs on  hs.id = hostel_leave.student_id
                                 join hostel_room hr on hr.id = hs.room_id
                                 where hs.id = ANY(%s) 
                                                            """
                self.env.cr.execute(query, (student_ids,))
                result = self.env.cr.dictfetchall()
                print('result', result)
            # both room and student here
            if room_ids and student_ids:
                print('room_ids and student_ids')
                query = """
                                 select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                                join hostel_student hs on  hs.id = hostel_leave.student_id
                                join hostel_room hr on hr.id = hs.room_id
                                where hs.id = ANY(%s) and hr.id = ANY(%s)
                                                           """
                self.env.cr.execute(query, (student_ids, room_ids))
                result = self.env.cr.dictfetchall()
                print('result', result)

        # with date start and end
        if student_ids == [] and room_ids == []:
            print('student_ids ==[] and room_ids ==[]')
            if start_date and arrival_date:
                print('start_date and arrival_date:')

                query = """
                                      select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                                     join hostel_student hs on  hs.id = hostel_leave.student_id
                                     join hostel_room hr on hr.id = hs.room_id
                                     where  leave_date =(%s) OR arrival_date =(%s)
                                                                """
                self.env.cr.execute(query, (start_date, arrival_date))
                result = self.env.cr.dictfetchall()
                print('result', result)

            # with only start date
            if arrival_date == False and start_date:
                print('arrival_date == False:')
                query = """
                                     select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                                    join hostel_student hs on  hs.id = hostel_leave.student_id
                                    join hostel_room hr on hr.id = hs.room_id
                                    where  leave_date =(%s)
                                                               """
                self.env.cr.execute(query, (start_date,))
                result = self.env.cr.dictfetchall()
                print('result', result)

            elif start_date == False and arrival_date:
                print('start_date == False:')
                query = """
                                     select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                                    join hostel_student hs on  hs.id = hostel_leave.student_id
                                    join hostel_room hr on hr.id = hs.room_id
                                    where  arrival_date =(%s)
                                                               """
                self.env.cr.execute(query, (arrival_date,))
                result = self.env.cr.dictfetchall()
                print('result', result)

        if student_ids:
            print('student_ids:')
            if start_date or arrival_date:
                if start_date == False:
                    print('if')
                    start_date = '01-01-2000'
                elif arrival_date == False:
                    print('elif')
                    arrival_date = '01-01-2000'
                print('studnet with both s and e date')
                query = """
                                         select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                                        join hostel_student hs on  hs.id = hostel_leave.student_id
                                        join hostel_room hr on hr.id = hs.room_id
                                        where  leave_date =(%s) or arrival_date =(%s) or hs.id = ANY(%s)
                                                                   """
                self.env.cr.execute(query, (start_date, arrival_date, student_ids))
                result = self.env.cr.dictfetchall()
                print('result', result)

        if room_ids:
            print('room_ids:')
            if start_date or arrival_date:
                print('start_date or arrival_date:')
                if start_date == False:
                    print('start_date == False:')
                    start_date = '01-01-2000'
                elif arrival_date == False:
                    print('arrival_date == False:')
                    arrival_date = '01-01-2000'
                query = """
                                                    select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                                                   join hostel_student hs on  hs.id = hostel_leave.student_id
                                                   join hostel_room hr on hr.id = hs.room_id
                                                   where  leave_date =(%s) or arrival_date =(%s) or hr.id = ANY(%s)
                                                                              """
                self.env.cr.execute(query, (start_date, arrival_date, room_ids))
                result = self.env.cr.dictfetchall()
                print('result', result)


        for rec in result:
            rec['s_date']=str(rec['s_date'])
            rec['end_date']=str(rec['end_date'])

        print(result)
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        sheet = workbook.add_worksheet()

        head = workbook.add_format({'align': 'center', 'bold': True, 'font_size': 12})
        col_head = workbook.add_format({'align': 'center', 'font_size': 8, 'border': 1})
        txt = workbook.add_format({'align': 'center', 'font_size': 7, 'border': 1})

        company =self.env.company.name
        street = self.env.company.street
        email = self.env.company.email
        phone = self.env.company.phone
        country = self.env.company.country_id.name
        state = self.env.company.state_id.name

        company_d =f"""
        {company}
         {country}
         {state}
         {street}
         {email}
         {phone}
         
        """

        sheet.merge_range('A1:F3', 'STUDENT LEAVE EXCEL REPORT', head)
        sheet.merge_range('A4:C9', company_d ,txt)

        # sheet.write('G1',company , txt)
        # sheet.write('G2',country , txt)
        # sheet.write('G3',state , txt)
        # sheet.write('G4',street , txt)
        # sheet.write('G5',email , txt)
        # sheet.write('G6',phone , txt)

        sheet.write('A10', 'SL NO:', col_head)
        sheet.write('B10', 'Name', col_head)
        sheet.write('C10', 'Room', col_head)
        sheet.write('D10', 'Leave Date', col_head)
        sheet.write('E10', 'Arrival Date', col_head)
        sheet.write('F10', 'Duration', col_head)

        num = 1
        for i, data in enumerate(result, start=11):  # Start at row 6 for products
            sheet.write(f'A{i}', num, txt)
            sheet.write(f'B{i}', data['name'], txt)
            sheet.write(f'C{i}', data['number'], txt)
            sheet.write(f'D{i}', data['s_date'], txt)
            sheet.write(f'E{i}', data['end_date'], txt)
            sheet.write(f'F{i}', data['duration'], txt)
            num += 1

        workbook.close()
        output.seek(0)
        response.stream.write(output.read())

class ReportLeaveRequest(models.AbstractModel):
    _name = 'report.hostel_management.leave_request_report_template'
    _description = 'PDF Report with  filters'

    def _get_report_values(self, docids, data=None):
        print('abstract')
        room_ids = data.get('room_ids')
        student_ids = data.get('student_ids')
        start_date  = data.get('start_date')
        arrival_date = data.get('arrival_date')
        print(start_date,arrival_date)


        #without date student and room
        if start_date or arrival_date == False:
            print('start_date or arrival_date')

            if student_ids == [] and room_ids != []:
                print('student_ids == []')
                query = """
                             select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                            join hostel_student hs on  hs.id = hostel_leave.student_id
                            join hostel_room hr on hr.id = hs.room_id
                            where hr.id = ANY(%s)  
                                                     """
                self.env.cr.execute(query, (room_ids,))
                result = self.env.cr.dictfetchall()
                print('result', result)
            elif room_ids == [] and student_ids != []:
                print('room_ids == []')
                query = """
                          select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                         join hostel_student hs on  hs.id = hostel_leave.student_id
                         join hostel_room hr on hr.id = hs.room_id
                         where hs.id = ANY(%s) 
                                                    """
                self.env.cr.execute(query,(student_ids,))
                result = self.env.cr.dictfetchall()
                print('result', result)
            #both room and student here
            if room_ids and student_ids:
                print('room_ids and student_ids')
                query = """
                         select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                        join hostel_student hs on  hs.id = hostel_leave.student_id
                        join hostel_room hr on hr.id = hs.room_id
                        where hs.id = ANY(%s) and hr.id = ANY(%s)
                                                   """
                self.env.cr.execute(query, (student_ids,room_ids))
                result = self.env.cr.dictfetchall()
                print('result', result)


        #with date start and end
        if student_ids ==[] and room_ids ==[]:
            print('student_ids ==[] and room_ids ==[]')
            if start_date and arrival_date:
                 print('start_date and arrival_date:')

                 query = """
                              select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                             join hostel_student hs on  hs.id = hostel_leave.student_id
                             join hostel_room hr on hr.id = hs.room_id
                             where  leave_date =(%s) OR arrival_date =(%s)
                                                        """
                 self.env.cr.execute(query, (start_date, arrival_date))
                 result = self.env.cr.dictfetchall()
                 print('result', result)

            # with only start date
            if arrival_date == False and start_date:
                print('arrival_date == False:')
                query = """
                             select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                            join hostel_student hs on  hs.id = hostel_leave.student_id
                            join hostel_room hr on hr.id = hs.room_id
                            where  leave_date =(%s)
                                                       """
                self.env.cr.execute(query, (start_date,))
                result = self.env.cr.dictfetchall()
                print('result', result)

            elif start_date == False and arrival_date:
                print('start_date == False:')
                query = """
                             select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                            join hostel_student hs on  hs.id = hostel_leave.student_id
                            join hostel_room hr on hr.id = hs.room_id
                            where  arrival_date =(%s)
                                                       """
                self.env.cr.execute(query, (arrival_date,))
                result = self.env.cr.dictfetchall()
                print('result', result)

        if student_ids:
            print('student_ids:')
            if start_date or arrival_date:
                if start_date == False:
                    print('if')
                    start_date ='01-01-2000'
                elif arrival_date == False:
                    print('elif')
                    arrival_date ='01-01-2000'
                print('studnet with both s and e date')
                query = """
                                 select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                                join hostel_student hs on  hs.id = hostel_leave.student_id
                                join hostel_room hr on hr.id = hs.room_id
                                where  leave_date =(%s) or arrival_date =(%s) or hs.id = ANY(%s)
                                                           """
                self.env.cr.execute(query, (start_date,arrival_date,student_ids))
                result = self.env.cr.dictfetchall()
                print('result', result)

        if room_ids:
            print('room_ids:')
            if start_date or arrival_date:
                print('start_date or arrival_date:')
                if start_date == False:
                    print('start_date == False:')
                    start_date = '01-01-2000'
                elif arrival_date == False:
                    print('arrival_date == False:')
                    arrival_date = '01-01-2000'
                query = """
                                            select hs.name as name,hr.number as number,leave_date as s_date,arrival_date as end_date,duration from hostel_leave
                                           join hostel_student hs on  hs.id = hostel_leave.student_id
                                           join hostel_room hr on hr.id = hs.room_id
                                           where  leave_date =(%s) or arrival_date =(%s) or hr.id = ANY(%s)
                                                                      """
                self.env.cr.execute(query, (start_date, arrival_date, room_ids))
                result = self.env.cr.dictfetchall()
                print('result', result)



        print('====================',result)
        return {
            'doc_ids': docids,
            'doc_model': 'hostel_leave',
            'data': data,
            'records': result,
        }

