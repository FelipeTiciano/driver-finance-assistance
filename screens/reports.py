
import customtkinter as ctk

from tkinter import messagebox, filedialog
from datetime import datetime, date
from tkcalendar import DateEntry

from core.branding import SIGNATURE, PROJECT_NAME
from core.database import get_work_sessions_by_period

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


class ReportsScreen(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="#10141D")

        self.create_interface()

    def create_interface(self):

        today = date.today()
        first_day = today.replace(day=1)

        ctk.CTkLabel(
            self,
            text="Relatórios",
            font=("Segoe UI", 28, "bold"),
            text_color="white"
        ).pack(anchor="w", padx=35, pady=(30, 5))

        ctk.CTkLabel(
            self,
            text="Gere relatórios financeiros em PDF.",
            text_color="#8993A4"
        ).pack(anchor="w", padx=35, pady=(0, 25))

        form = ctk.CTkFrame(
            self,
            fg_color="#1A2230",
            corner_radius=12
        )

        form.pack(fill="x", padx=35, pady=10)

        ctk.CTkLabel(
            form,
            text="Data inicial",
            text_color="#D0D5DD"
        ).grid(
            row=0,
            column=0,
            padx=20,
            pady=(20, 5),
            sticky="w"
        )

        self.start_entry = DateEntry(
            form,
            width=19,
            date_pattern="dd-mm-yyyy",
            background="#16A36A",
            foreground="white",
            borderwidth=0,
            year=first_day.year,
            month=first_day.month,
            day=first_day.day,
            font=("Segoe UI", 11)
        )

        self.start_entry.grid(
            row=1,
            column=0,
            padx=20,
            pady=(0, 20),
            sticky="w"
        )

        ctk.CTkLabel(
            form,
            text="Data final",
            text_color="#D0D5DD"
        ).grid(
            row=0,
            column=1,
            padx=20,
            pady=(20, 5),
            sticky="w"
        )

        self.end_entry = DateEntry(
            form,
            width=19,
            date_pattern="dd-mm-yyyy",
            background="#16A36A",
            foreground="white",
            borderwidth=0,
            year=today.year,
            month=today.month,
            day=today.day,
            font=("Segoe UI", 11)
        )

        self.end_entry.grid(
            row=1,
            column=1,
            padx=20,
            pady=(0, 20),
            sticky="w"
        )

        ctk.CTkButton(
            self,
            text="GERAR RELATÓRIO PDF",
            height=45,
            width=250,
            fg_color="#16A36A",
            hover_color="#128454",
            font=("Segoe UI", 13, "bold"),
            command=self.generate_report
        ).pack(
            anchor="w",
            padx=35,
            pady=25
        )

        ctk.CTkLabel(
            self,
            text=(
                "O relatório incluirá faturamento, custos, lucro, "
                "quilometragem, horas e detalhamento dos turnos."
            ),
            text_color="#8993A4",
            font=("Segoe UI", 12),
            wraplength=650,
            justify="left"
        ).pack(
            anchor="w",
            padx=35
        )

    def money(self, value):

        return (
            f"R$ {value:,.2f}"
            .replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
        )

    def generate_report(self):

        try:

            start_input = self.start_entry.get_date()
            end_input = self.end_entry.get_date()

            if start_input > end_input:

                messagebox.showerror(
                    "Datas inválidas",
                    "A data inicial não pode ser posterior à data final."
                )

                return

            start_date = start_input.strftime("%Y-%m-%d")
            end_date = end_input.strftime("%Y-%m-%d")

            start_display = start_input.strftime("%d/%m/%Y")
            end_display = end_input.strftime("%d/%m/%Y")

            records = get_work_sessions_by_period(
                start_date,
                end_date
            )

            if not records:

                messagebox.showinfo(
                    "Relatórios",
                    "Não existem turnos registrados neste período."
                )

                return

            file_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("Arquivo PDF", "*.pdf")],
                initialfile="relatorio_driver_finance_assistance.pdf"
            )

            if not file_path:
                return

            self.create_pdf(
                file_path,
                records,
                start_display,
                end_display
            )

            messagebox.showinfo(
                "Relatório gerado",
                f"PDF salvo com sucesso:\n{file_path}"
            )

        except Exception as error:

            messagebox.showerror(
                "Erro",
                f"Não foi possível gerar o relatório:\n{error}"
            )

    def create_pdf(self, file_path, records, start_date, end_date):

        income = sum(r[5] for r in records)
        km = sum(r[6] for r in records)
        hours = sum(r[4] for r in records)
        liters = sum(r[10] for r in records)
        fuel = sum(r[11] for r in records)
        maintenance = sum(r[12] for r in records)
        wear = sum(r[13] for r in records)
        expenses = sum(r[14] for r in records)
        profit = sum(r[15] for r in records)

        total_costs = fuel + maintenance + wear + expenses

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=18,
            textColor=colors.HexColor("#176B41"),
            alignment=TA_CENTER,
            spaceAfter=8
        )

        subtitle_style = ParagraphStyle(
            "ReportSubtitle",
            parent=styles["Normal"],
            fontSize=9,
            textColor=colors.HexColor("#555555"),
            alignment=TA_CENTER
        )

        section_style = ParagraphStyle(
            "SectionTitle",
            parent=styles["Heading2"],
            fontSize=11,
            textColor=colors.HexColor("#176B41"),
            spaceBefore=12,
            spaceAfter=7
        )

        signature_style = ParagraphStyle(
            "SignatureStyle",
            parent=styles["Normal"],
            fontSize=8,
            textColor=colors.HexColor("#777777"),
            alignment=TA_CENTER
        )

        document = SimpleDocTemplate(
            file_path,
            pagesize=landscape(A4),
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm
        )

        content = []

        content.append(
            Paragraph(PROJECT_NAME.upper(), title_style)
        )

        content.append(
            Paragraph(
                f"Relatório financeiro | {start_date} até {end_date}",
                subtitle_style
            )
        )

        content.append(Spacer(1, 12))

        content.append(
            Paragraph("RESUMO FINANCEIRO", section_style)
        )

        summary_data = [
            [
                "Faturamento bruto",
                "Combustível",
                "Outros custos",
                "Lucro estimado"
            ],
            [
                self.money(income),
                self.money(fuel),
                self.money(maintenance + wear + expenses),
                self.money(profit)
            ],
            [
                "KM rodados",
                "Horas trabalhadas",
                "Litros consumidos",
                "Custo total"
            ],
            [
                f"{km:.1f} km",
                f"{hours:.1f} h",
                f"{liters:.2f} L",
                self.money(total_costs)
            ]
        ]

        summary_table = Table(
            summary_data,
            colWidths=[65 * mm] * 4
        )

        summary_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E7F3EC")),
            ("BACKGROUND", (0, 2), (-1, 2), colors.HexColor("#E7F3EC")),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#263238")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 2), (-1, 2), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D0D7D2")),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9)
        ]))

        content.append(summary_table)

        content.append(
            Paragraph("DETALHAMENTO DOS TURNOS", section_style)
        )

        table_data = [[
            "Data",
            "Horário",
            "Faturamento",
            "KM",
            "Horas",
            "Combustível",
            "Custo combustível",
            "Outros custos",
            "Lucro"
        ]]

        for r in records:

            date_formatted = datetime.strptime(
                r[1],
                "%Y-%m-%d"
            ).strftime("%d/%m/%Y")

            other_costs = r[12] + r[13] + r[14]

            table_data.append([
                date_formatted,
                f"{r[2]} - {r[3]}",
                self.money(r[5]),
                f"{r[6]:.1f}",
                f"{r[4]:.1f}",
                r[8],
                self.money(r[11]),
                self.money(other_costs),
                self.money(r[15])
            ])

        table = Table(
            table_data,
            repeatRows=1,
            colWidths=[
                24 * mm,
                25 * mm,
                27 * mm,
                17 * mm,
                17 * mm,
                22 * mm,
                29 * mm,
                27 * mm,
                27 * mm
            ]
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#176B41")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D0D7D2")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#F2F5F3")
            ]),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
        ]))

        content.append(table)
        content.append(Spacer(1, 12))

        content.append(
            Paragraph(
                f"Total de turnos: {len(records)} | "
                f"Manutenção: {self.money(maintenance)} | "
                f"Desgaste: {self.money(wear)} | "
                f"Outras despesas: {self.money(expenses)}",
                styles["Normal"]
            )
        )

        content.append(Spacer(1, 18))

        content.append(
            Paragraph(
                SIGNATURE,
                signature_style
            )
        )

        document.build(content)
