
import customtkinter as ctk

from tkinter import messagebox
from collections import defaultdict
from datetime import datetime, date

from tkcalendar import DateEntry

from core.database import get_work_sessions, delete_work_session


class HistoryScreen(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="#10141D")

        self.start_date = None
        self.end_date = None

        self.create_interface()

    def create_interface(self):

        ctk.CTkLabel(
            self,
            text="Histórico de trabalho",
            font=("Segoe UI", 26, "bold"),
            text_color="white"
        ).pack(anchor="w", padx=30, pady=(30, 5))

        ctk.CTkLabel(
            self,
            text="Consulte seus turnos e resultados por dia.",
            text_color="#8993A4"
        ).pack(anchor="w", padx=30, pady=(0, 20))

        # Área de filtros
        filter_frame = ctk.CTkFrame(
            self,
            fg_color="#1A2230",
            corner_radius=12
        )

        filter_frame.pack(
            fill="x",
            padx=30,
            pady=(0, 10)
        )

        today = date.today()
        first_day = today.replace(day=1)

        # Data inicial
        ctk.CTkLabel(
            filter_frame,
            text="Data inicial",
            text_color="#D0D5DD"
        ).grid(
            row=0,
            column=0,
            padx=15,
            pady=(12, 5),
            sticky="w"
        )

        self.start_entry = DateEntry(
            filter_frame,
            width=16,
            date_pattern="dd-mm-yyyy",
            background="#16A36A",
            foreground="white",
            borderwidth=0,
            year=first_day.year,
            month=first_day.month,
            day=first_day.day,
            font=("Segoe UI", 10)
        )

        self.start_entry.grid(
            row=1,
            column=0,
            padx=15,
            pady=(0, 12),
            sticky="w"
        )

        # Data final
        ctk.CTkLabel(
            filter_frame,
            text="Data final",
            text_color="#D0D5DD"
        ).grid(
            row=0,
            column=1,
            padx=15,
            pady=(12, 5),
            sticky="w"
        )

        self.end_entry = DateEntry(
            filter_frame,
            width=16,
            date_pattern="dd-mm-yyyy",
            background="#16A36A",
            foreground="white",
            borderwidth=0,
            year=today.year,
            month=today.month,
            day=today.day,
            font=("Segoe UI", 10)
        )

        self.end_entry.grid(
            row=1,
            column=1,
            padx=15,
            pady=(0, 12),
            sticky="w"
        )

        # Botão filtrar
        ctk.CTkButton(
            filter_frame,
            text="Filtrar",
            width=100,
            height=35,
            fg_color="#16A36A",
            hover_color="#128454",
            command=self.apply_filter
        ).grid(
            row=1,
            column=2,
            padx=10,
            pady=(0, 12)
        )

        # Botão limpar
        ctk.CTkButton(
            filter_frame,
            text="Limpar filtro",
            width=110,
            height=35,
            fg_color="#39475A",
            hover_color="#4A5A70",
            command=self.clear_filter
        ).grid(
            row=1,
            column=3,
            padx=10,
            pady=(0, 12)
        )

        # Indicador do período
        self.filter_label = ctk.CTkLabel(
            self,
            text="Exibindo todos os turnos",
            text_color="#8993A4",
            font=("Segoe UI", 11)
        )

        self.filter_label.pack(
            anchor="w",
            padx=35,
            pady=(0, 5)
        )

        # Área de registros
        self.container = ctk.CTkScrollableFrame(
            self,
            fg_color="#1A2230",
            corner_radius=12
        )

        self.container.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(5, 10)
        )

        self.load_records()

    def apply_filter(self):

        start = self.start_entry.get_date()
        end = self.end_entry.get_date()

        if start > end:
            messagebox.showerror(
                "Período inválido",
                "A data inicial não pode ser posterior à data final."
            )
            return

        self.start_date = start.strftime("%Y-%m-%d")
        self.end_date = end.strftime("%Y-%m-%d")

        self.filter_label.configure(
            text=(
                f"Período: {start.strftime('%d/%m/%Y')} "
                f"até {end.strftime('%d/%m/%Y')}"
            )
        )

        self.load_records()

    def clear_filter(self):

        self.start_date = None
        self.end_date = None

        self.filter_label.configure(
            text="Exibindo todos os turnos"
        )

        self.load_records()

    def load_records(self):

        for widget in self.container.winfo_children():
            widget.destroy()

        records = get_work_sessions()

        # Aplica o período selecionado
        if self.start_date and self.end_date:

            records = [
                record for record in records
                if self.start_date <= record[1] <= self.end_date
            ]

        if not records:

            ctk.CTkLabel(
                self.container,
                text="Nenhum turno encontrado neste período.",
                text_color="#8993A4"
            ).pack(pady=30)

            return

        # Agrupa os turnos pela data
        days = defaultdict(list)

        for record in records:
            days[record[1]].append(record)

        # Organiza as datas da mais recente para a mais antiga
        for daily_date in sorted(days.keys(), reverse=True):

            sessions = days[daily_date]

            total_income = sum(r[5] for r in sessions)
            total_hours = sum(r[4] for r in sessions)
            total_km = sum(r[6] for r in sessions)
            total_profit = sum(r[15] for r in sessions)

            try:
                display_date = datetime.strptime(
                    daily_date, "%Y-%m-%d"
                ).strftime("%d/%m/%Y")

            except ValueError:
                display_date = daily_date

            day_card = ctk.CTkFrame(
                self.container,
                fg_color="#202B3B",
                corner_radius=12
            )

            day_card.pack(
                fill="x",
                padx=10,
                pady=10
            )

            header = ctk.CTkFrame(
                day_card,
                fg_color="transparent"
            )

            header.pack(
                fill="x",
                padx=18,
                pady=(15, 5)
            )

            ctk.CTkLabel(
                header,
                text=display_date,
                font=("Segoe UI", 18, "bold"),
                text_color="#35D07F"
            ).pack(side="left")

            ctk.CTkLabel(
                header,
                text=f"{len(sessions)} turno(s)",
                text_color="#8993A4"
            ).pack(side="right")

            summary = (
                f"Faturamento: R$ {total_income:.2f}    |    "
                f"Lucro estimado: R$ {total_profit:.2f}\n"
                f"Horas: {total_hours:.2f} h    |    "
                f"Quilômetros: {total_km:.1f} km"
            )

            ctk.CTkLabel(
                day_card,
                text=summary,
                justify="left",
                font=("Segoe UI", 13, "bold"),
                text_color="white"
            ).pack(
                anchor="w",
                padx=18,
                pady=(5, 12)
            )

            for record in sessions:
                self.create_session_card(day_card, record)

    def create_session_card(self, parent, record):

        session_id = record[0]
        start_time = record[2]
        end_time = record[3]
        hours = record[4]
        income = record[5]
        km = record[6]
        consumption = record[7]
        fuel_type = record[8]
        liters = record[10]
        fuel_cost = record[11]
        maintenance = record[12]
        wear = record[13]
        expenses = record[14]
        net_income = record[15]

        card = ctk.CTkFrame(
            parent,
            fg_color="#303D50",
            corner_radius=8
        )

        card.pack(
            fill="x",
            padx=15,
            pady=5
        )

        info = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        info.pack(
            side="left",
            fill="both",
            expand=True,
            padx=12,
            pady=10
        )

        ctk.CTkLabel(
            info,
            text=f"Turno: {start_time} - {end_time}",
            font=("Segoe UI", 14, "bold"),
            text_color="white"
        ).pack(anchor="w")

        ctk.CTkLabel(
            info,
            text=(
                f"Faturamento: R$ {income:.2f} | "
                f"{hours:.2f} horas | {km:.1f} km"
            ),
            text_color="#D0D5DD"
        ).pack(anchor="w", pady=3)

        ctk.CTkLabel(
            info,
            text=(
                f"{fuel_type} | {liters:.2f} litros | "
                f"{consumption:.2f} km/L | "
                f"Combustível: R$ {fuel_cost:.2f}"
            ),
            text_color="#D0D5DD"
        ).pack(anchor="w", pady=3)

        ctk.CTkLabel(
            info,
            text=(
                f"Manutenção: R$ {maintenance:.2f} | "
                f"Desgaste: R$ {wear:.2f} | "
                f"Outras despesas: R$ {expenses:.2f}"
            ),
            text_color="#8993A4"
        ).pack(anchor="w", pady=3)

        ctk.CTkLabel(
            info,
            text=f"Lucro estimado: R$ {net_income:.2f}",
            font=("Segoe UI", 13, "bold"),
            text_color="#35D07F"
        ).pack(anchor="w")

        ctk.CTkButton(
            card,
            text="Excluir",
            width=75,
            fg_color="#B83232",
            hover_color="#8F2525",
            command=lambda rid=session_id: self.delete_record(rid)
        ).pack(side="right", padx=12)

    def delete_record(self, session_id):

        confirm = messagebox.askyesno(
            "Excluir turno",
            "Tem certeza que deseja excluir este turno?"
        )

        if confirm:

            delete_work_session(session_id)
            self.load_records()

            messagebox.showinfo(
                "Driver Finance Assistance",
                "Turno excluído com sucesso."
            )
