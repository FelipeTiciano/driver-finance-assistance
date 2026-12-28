
import customtkinter as ctk

from core.branding import SIGNATURE
from core.database import get_work_sessions

from datetime import date, timedelta
from collections import defaultdict

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class Dashboard(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(
            master,
            fg_color=("#F2F4F7", "#10141D")
        )

        self.period = "Todo o período"

        self.create_interface()

    def get_colors(self):

        if ctk.get_appearance_mode() == "Dark":
            return {
                "background": "#1A2230",
                "text": "#FFFFFF",
                "secondary": "#8993A4",
                "grid": "#354052",
                "income": "#35D07F",
                "profit": "#4EA1FF"
            }

        return {
            "background": "#FFFFFF",
            "text": "#202938",
            "secondary": "#667085",
            "grid": "#DCE2EA",
            "income": "#159957",
            "profit": "#2878C7"
        }

    def format_currency(self, value):
        return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    def create_card(
        self,
        parent,
        title,
        value,
        column,
        row,
        color=None
    ):

        colors = self.get_colors()

        card = ctk.CTkFrame(
            parent,
            fg_color=("#FFFFFF", "#1A2230"),
            corner_radius=12
        )

        card.grid(
            row=row,
            column=column,
            padx=8,
            pady=8,
            sticky="nsew"
        )

        ctk.CTkLabel(
            card,
            text=title.upper(),
            font=("Segoe UI", 11, "bold"),
            text_color=colors["secondary"]
        ).pack(
            anchor="w",
            padx=18,
            pady=(17, 7)
        )

        ctk.CTkLabel(
            card,
            text=value,
            font=("Segoe UI", 22, "bold"),
            text_color=color or colors["text"]
        ).pack(
            anchor="w",
            padx=18,
            pady=(0, 17)
        )

    def filter_records(self, records):

        today = date.today()

        if self.period == "Hoje":
            start = today
            end = today

        elif self.period == "Esta semana":
            start = today - timedelta(days=today.weekday())
            end = today

        elif self.period == "Este mês":
            start = today.replace(day=1)
            end = today

        else:
            return records

        return [
            record for record in records
            if start.isoformat() <= record[1] <= end.isoformat()
        ]

    def change_period(self, selected_period):

        self.period = selected_period
        self.create_interface()

    def create_chart(self, parent, records):

        colors = self.get_colors()

        daily_data = defaultdict(
            lambda: {
                "income": 0,
                "profit": 0
            }
        )

        for record in records:

            session_date = record[1]

            daily_data[session_date]["income"] += record[5]
            daily_data[session_date]["profit"] += record[15]

        dates = sorted(daily_data.keys())

        labels = [
            date.fromisoformat(day).strftime("%d/%m")
            for day in dates
        ]

        income_values = [
            daily_data[day]["income"]
            for day in dates
        ]

        profit_values = [
            daily_data[day]["profit"]
            for day in dates
        ]

        figure = Figure(
            figsize=(9, 3.2),
            dpi=100,
            facecolor=colors["background"]
        )

        axis = figure.add_subplot(111)
        axis.set_facecolor(colors["background"])

        axis.plot(
            labels,
            income_values,
            color=colors["income"],
            linewidth=2.5,
            marker="o",
            markersize=5,
            label="Faturamento bruto"
        )

        axis.plot(
            labels,
            profit_values,
            color=colors["profit"],
            linewidth=2.5,
            marker="o",
            markersize=5,
            label="Lucro líquido"
        )

        axis.set_title(
            "Evolução financeira por dia",
            color=colors["text"],
            fontsize=13,
            fontweight="bold",
            loc="left",
            pad=15
        )

        axis.tick_params(
            axis="x",
            colors=colors["secondary"],
            labelsize=9
        )

        axis.tick_params(
            axis="y",
            colors=colors["secondary"],
            labelsize=9
        )

        axis.grid(
            True,
            axis="y",
            linestyle="--",
            alpha=0.35,
            color=colors["grid"]
        )

        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)

        axis.spines["bottom"].set_color(colors["grid"])
        axis.spines["left"].set_color(colors["grid"])

        axis.legend(
            loc="upper left",
            frameon=False,
            labelcolor=colors["text"],
            fontsize=9
        )

        if len(labels) > 12:
            step = max(1, len(labels) // 10)

            for index, label in enumerate(axis.get_xticklabels()):
                label.set_visible(index % step == 0)

        figure.tight_layout(pad=2)

        canvas = FigureCanvasTkAgg(
            figure,
            master=parent
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=12,
            pady=10
        )

    def create_interface(self):

        for widget in self.winfo_children():
            widget.destroy()

        colors = self.get_colors()

        ctk.CTkLabel(
            self,
            text="Visão geral",
            font=("Segoe UI", 27, "bold"),
            text_color=colors["text"]
        ).pack(
            anchor="w",
            padx=30,
            pady=(30, 5)
        )

        self.period_selector = ctk.CTkSegmentedButton(
            self,
            values=[
                "Hoje",
                "Esta semana",
                "Este mês",
                "Todo o período"
            ],
            command=self.change_period,
            selected_color="#16A36A",
            selected_hover_color="#128454"
        )

        self.period_selector.pack(
            anchor="w",
            padx=30,
            pady=(15, 15)
        )

        self.period_selector.set(self.period)

        all_records = get_work_sessions()
        records = self.filter_records(all_records)

        if not records:

            ctk.CTkLabel(
                self,
                text="Nenhum turno registrado neste período.",
                text_color=colors["secondary"],
                font=("Segoe UI", 14)
            ).pack(
                anchor="w",
                padx=30,
                pady=25
            )

            ctk.CTkLabel(
                self,
                text=SIGNATURE,
                font=("Segoe UI", 10),
                text_color=colors["secondary"]
            ).pack(
                side="bottom",
                pady=10
            )

            return

        # Consolidação financeira

        income = sum(r[5] for r in records)
        km = sum(r[6] for r in records)
        hours = sum(r[4] for r in records)

        liters = sum(r[10] for r in records)
        fuel = sum(r[11] for r in records)
        maintenance = sum(r[12] for r in records)
        wear = sum(r[13] for r in records)
        expenses = sum(r[14] for r in records)

        total_expenses = (
            fuel
            + maintenance
            + wear
            + expenses
        )

        net_profit = sum(r[15] for r in records)

        gross_per_hour = income / hours if hours else 0
        net_per_hour = net_profit / hours if hours else 0

        gross_per_km = income / km if km else 0
        net_per_km = net_profit / km if km else 0

        cost_per_km = total_expenses / km if km else 0

        average_consumption = km / liters if liters else 0

        total_days = len(set(r[1] for r in records))

        ctk.CTkLabel(
            self,
            text=(
                f"Resumo de {len(records)} turnos "
                f"em {total_days} dias trabalhados"
            ),
            font=("Segoe UI", 13),
            text_color=colors["secondary"]
        ).pack(
            anchor="w",
            padx=30,
            pady=(5, 15)
        )

        # Indicadores financeiros

        cards = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        cards.pack(
            fill="x",
            padx=22
        )

        for column in range(3):
            cards.grid_columnconfigure(column, weight=1)

        self.create_card(
            cards,
            "Faturamento bruto",
            self.format_currency(income),
            0, 0,
            "#35D07F"
        )

        self.create_card(
            cards,
            "Combustível",
            self.format_currency(fuel),
            1, 0,
            "#F0B44D"
        )

        self.create_card(
            cards,
            "Lucro líquido",
            self.format_currency(net_profit),
            2, 0,
            "#35D07F" if net_profit >= 0 else "#E05B5B"
        )

        self.create_card(
            cards,
            "Quilômetros rodados",
            f"{km:,.1f} km",
            0, 1
        )

        self.create_card(
            cards,
            "Horas trabalhadas",
            f"{hours:,.1f} h",
            1, 1
        )

        self.create_card(
            cards,
            "Custo por KM",
            self.format_currency(cost_per_km),
            2, 1
        )

        self.create_card(
            cards,
            "Faturamento por hora",
            self.format_currency(gross_per_hour),
            0, 2
        )

        self.create_card(
            cards,
            "Lucro líquido por hora",
            self.format_currency(net_per_hour),
            1, 2,
            "#35D07F" if net_per_hour >= 0 else "#E05B5B"
        )

        self.create_card(
            cards,
            "Lucro líquido por KM",
            self.format_currency(net_per_km),
            2, 2,
            "#35D07F" if net_per_km >= 0 else "#E05B5B"
        )

        # Gráfico financeiro

        chart_container = ctk.CTkFrame(
            self,
            fg_color=colors["background"],
            corner_radius=12
        )

        chart_container.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(15, 5)
        )

        self.create_chart(
            chart_container,
            records
        )

        # Detalhamento dos custos

        details = ctk.CTkFrame(
            self,
            fg_color=("#FFFFFF", "#1A2230"),
            corner_radius=12
        )

        details.pack(
            fill="x",
            padx=30,
            pady=(10, 15)
        )

        ctk.CTkLabel(
            details,
            text="DETALHAMENTO DOS CUSTOS",
            font=("Segoe UI", 12, "bold"),
            text_color=colors["secondary"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(15, 8)
        )

        details_text = (
            f"Combustível: {self.format_currency(fuel)}\n"
            f"Manutenção provisionada: {self.format_currency(maintenance)}\n"
            f"Desgaste provisionado: {self.format_currency(wear)}\n"
            f"Outras despesas: {self.format_currency(expenses)}\n"
            f"Total de custos: {self.format_currency(total_expenses)}\n\n"
            f"Combustível consumido: {liters:.2f} litros\n"
            f"Consumo médio calculado: {average_consumption:.2f} km/L"
        )

        ctk.CTkLabel(
            details,
            text=details_text,
            justify="left",
            text_color=colors["text"],
            font=("Segoe UI", 13)
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 15)
        )

        ctk.CTkLabel(
            self,
            text=SIGNATURE,
            font=("Segoe UI", 10),
            text_color=colors["secondary"]
        ).pack(
            pady=(0, 8)
        )
