# -*- coding: utf-8 -*-

from reportlab.platypus import BaseDocTemplate, PageTemplate, Paragraph, Spacer, Image, Frame, Table
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from django.conf import settings


pdfmetrics.registerFont(TTFont('Arial', settings.BASE_DIR+'/arial.ttf', 'UTF-8'))


class DiagnostikaPageTemplate(PageTemplate):
    """
    Default page template with header with logo and with footer with contacts
    """
    def _header(self, canvas, doc):
        canvas.saveState()
        logo = Image(settings.BASE_DIR+"/logo.png")
        w, h = logo.wrap(doc.width, doc.height)
        logo.drawOn(canvas, doc.width/2-w/2, doc.pagesize[1] - doc.topMargin + (doc.topMargin-h)/2)
        canvas.restoreState()

    def _footer(self, canv, doc):
        pass

    def beforeDrawPage(self, canv, doc):
        self._header(canv, doc)
        self._footer(canv, doc)


class SummaryPdfMaker(object):
    def __init__(self, out_fn, summary_data):
        doc = BaseDocTemplate(out_fn, pagesize=A4, rightMargin=15, leftMargin=15, topMargin=72, bottomMargin=20,
                              showBoundary=False)

        normal_frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='normal')
        default_page = DiagnostikaPageTemplate(frames=normal_frame)
        doc.addPageTemplates(default_page)
        self._doc = doc
        self._data = summary_data
        self._story = []
        self._styles = getSampleStyleSheet()

    def _add_title(self):
        style = self._styles['Title']
        style.fontName = 'Arial'
        p = Paragraph(u"Резюме на вакансию {0}".format(self._data['position']).upper(), style=style)
        self._story.append(p)

    def _add_heading(self, text, style=None):
        if not style:
            style = self._styles['Heading1']
            style.fontName = 'Arial'

        p = Paragraph(text, style=style)
        self._story.append(p)

    def _add_table(self, table_title, table_lookup, data, style_title=None, style_data=None):
        # add heading
        if not style_title:
            style_title = self._styles['Heading1']
            style_title.fontName = 'Arial'
        if table_title:
            self._add_heading(table_title, style_title)

        # add table
        # set style table item
        if not style_data:
            style_data = self._styles['Normal']
            style_data.fontName = 'Arial'

        table_data = []
        for item in table_lookup:
            if len(item) == 2:
                format_str = u"{0}"
                add_data = [data[item[1]]]
            elif len(item) == 3:
                format_str = item[2]
                add_data = [data[key] for key in item[1]]

            table_data.append(
                (Paragraph(item[0], style=style_data), Paragraph(format_str.format(*add_data), style=style_data))
            )

        n_row = len(table_data)
        n_col = len(table_data[0])
        table = Table(data=table_data,
                      colWidths=self._doc.width / n_col,
                      style=[
                          ('FONTNAME', (0, 0), (n_col - 1, n_row - 1), 'Arial'),
                          ('ALIGN', (0, 0), (n_col - 1, n_row - 1), 'LEFT'),
                          ('BOX', (0, 0), (n_col - 1, n_row - 1), 0.25, colors.black),
                          ('GRID', (0, 0), (n_col - 1, n_row - 1), 0.25, colors.black),
                          ('VALIGN', (0, 0), (n_col - 1, n_row - 1), 'TOP'),
                      ])
        self._story.append(table)
        self._story.append(Spacer(0, 10))

    def _add_medical_info(self):
        # create a lookup table with title, data keys and format string mapping. If format string is omitted,
        #  "{0}" is used
        table_lookup = [
            (u'Медицинские ограничения', 'medical_restrictions'),
            (u'Перенесенные заболевания', 'past_illnesses'),
            (u'Наличие мед. книжки', 'med_record'),
            (u'Курит ли кандидат', 'is_smoke'),
        ]

        self._add_table(u"Медицинская информация", table_lookup, self._data)

    def _add_personal_info(self):
        # create a lookup table with title, data keys and format string mapping. If format string is omitted,
        #  "{0}" is used
        table_lookup = [
            (u'ФИО', 'full_name'),
            (u'Дата рождения', 'birthday'),
            (u'Паспорт', ('passport_series', 'passport_number'), u"{0} №{1}" ),
            (u'Адрес проживания', 'address_live'),
            (u'Адрес прописки', 'address_registration'),
            (u'Контактная информацияя', ('phone_number', 'email'), u"Телефон: {0} <br/> Email: {1}"),
            (u'Семейное положение', 'family_status'),
            (u'Уровень владений компьютером', 'it_level'),
            (u'Зарплатные ожидания', 'salary'),
            (u'Желаемый режим работы', ('days_of_work', 'hours_in_day'), u"{0} дня/дней в неделю, {1} часа/часов в день"),
        ]

        # add table with personal data
        self._add_table(u"Общая информация", table_lookup, self._data)

    def _add_education(self):
        education = self._data['education']

        # if no education - do nothing
        if not education:
            return

        self._add_heading(u"Образование")
        for item in education:
            table_lookup = [
                (u"Название", 'name'),
                (u"Факультет", 'department'),
                (u"Специализация", 'specialization'),
                (u"Год окончания", 'year_finished')
            ]

            self._add_table("", table_lookup, item)

    def _add_prev_works(self):
        prev_works = self._data['prev_works']

        # if no previous works - do nothing
        if not prev_works:
            return

        self._add_heading(u"Предыдущие места работы")
        for work in prev_works:
            table_lookup = [
                (u'Название организации', 'company_name'),
                (u'Должность', 'position'),
                (u'Период работы', 'time_of_work'),
            ]
            self._add_table("", table_lookup, work)

    def _add_references(self):
        references = self._data['references']

        # if no references - do nothing
        if not references:
            return

        self._add_heading(u"Рекомендации")
        for reference in references:
            table_lookup = [
                (u'ФИО', 'name'),
                (u'Место работы', 'place_of_work'),
                (u'Контакты', 'contacts'),
            ]
            self._add_table("", table_lookup, reference)

    def _add_self_description(self):
        self._add_heading(u"Дополнительная информация")
        style = self._styles['Normal']
        style.fontName = 'Arial'
        p = Paragraph(self._data['self_description'], style=style)
        self._story.append(p)

    def build(self):
        self._add_title()
        self._add_personal_info()
        self._add_medical_info()
        self._add_education()
        self._add_prev_works()
        self._add_references()
        self._add_self_description()
        self._doc.build(self._story)



