import customtkinter as ctk
from tkinter import messagebox
from datetime import date, datetime

from core.database import get_settings, save_daily_record


class DailyEntryScreen(ctk.CTkFrame):

    def __init__(self, master, on_saved=None):
        super().__init__(master, fg_color="#10141D")

        self.on_saved = on_saved
        self.settings = get_settings()

        self.create_interface()

    def create_field(self, parent, label, row, default=""):

        ctk.CTkLabel(
            parent,
            text=label,
            text_color="#D0D5DD",
            font=("Segoe UI", 13)
        ).grid(
            row=row,
            column=0,
            padx=20,
            pady=(12, 4),
            sticky="w"
        )

        entry = ctk.CTkEntry(
            parent,
            height=38,
            width=260,
            placeholder_text="Digite aqui"
        )

        entry.grid(
            row=row + 1,
            column=0,
            padx=20,
            pady=4,
            sticky="w"
        )

        if default != "":
            entry.insert(0, str(default))

        return entry

    def create_interface(self):

        ctk.CTkLabel(
            self,
            text="Nova diária",
            font=("Segoe UI", 26, "bold"),
            text_color="white"
        ).pack(
            anchor="w",
            padx=35,
            pady=(30, 5)
        )

        ctk.CTkLabel(
            self,
            text="Registre seus ganhos e os custos da jornada.",
            font=("Segoe UI", 13),
            text_color="#8993A4"
        ).pack(
            anchor="w",
            padx=35,
            pady=(0, 20)
        )

        form = ctk.CTkFrame(
            self,
            fg_color="#1A2230",
            corner_radius=14
        )

        form.pack(
            fill="x",
            padx=35,
            pady=5
        )

        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)

        settings = self.settings

        # DATA
        self.date_entry = self.create_field(
            form,
            "Data da diária (DD-MM-AAAA)",
            0,
            date.today().strftime("%d-%m-%Y")
        )

        # HORAS
        self.hours_entry = self.create_field(
            form,
            "Horas trabalhadas",
            2
        )

        # FATURAMENTO
        self.income_entry = self.create_field(
            form,
            "Faturamento bruto (R$)",
            4
        )

        # KM
        self.km_entry = self.create_field(
            form,
            "Quilômetros rodados (KM)",
            6
        )

        # CONSUMO
        self.consumption_entry = self.create_field(
            form,
            "Consumo do dia (KM/L)",
            8,
            settings[0] if settings else 10.3
        )

        # PREÇO COMBUSTÍVEL
        self.fuel_price_entry = self.create_field(
            form,
            "Preço do combustível (R$/L)",
            10,
            settings[2] if settings else 4.40
        )

        # OUTRAS DESPESAS
        self.other_expenses_entry = self.create_field(
            form,
            "Outras despesas (R$)",
            12,
            "0"
        )

        # TIPO DE COMBUSTÍVEL
        ctk.CTkLabel(
            form,
            text="Combustível",
            text_color="#D0D5DD",
            font=("Segoe UI", 13)
        ).grid(
            row=0,
            column=1,
            padx=20,
            pady=(12, 4),
            sticky="w"
        )

        self.fuel_type = ctk.CTkOptionMenu(
            form,
            values=["Etanol", "Gasolina"],
            width=260,
            height=38
        )

        self.fuel_type.grid(
            row=1,
            column=1,
            padx=20,
            pady=4,
            sticky="w"
        )

        self.fuel_type.set(
            settings[1] if settings else "Etanol"
        )

        ctk.CTkLabel(
            form,
            text="Os valores de consumo e combustível podem ser alterados em cada diária.",
            text_color="#8993A4",
            font=("Segoe UI", 11)
        ).grid(
            row=14,
            column=0,
            columnspan=2,
            padx=20,
            pady=15,
            sticky="w"
        )

        self.preview = ctk.CTkLabel(
            self,
            text="Preencha os dados para registrar sua diária.",
            font=("Segoe UI", 13),
            text_color="#35D07F"
        )

        self.preview.pack(
            anchor="w",
            padx=35,
            pady=15
        )

        ctk.CTkButton(
            self,
            text="SALVAR DIÁRIA",
            height=45,
            width=220,
            fg_color="#16A36A",
            hover_color="#128454",
            command=self.save
        ).pack(
            anchor="w",
            padx=35,
            pady=10
        )

    def save(self):

        try:

            # Data digitada pelo usuário: DD-MM-AAAA
            daily_date_input = self.date_entry.get().strip()

            # Valida a data e converte para o formato do banco: AAAA-MM-DD
            daily_date = datetime.strptime(
                daily_date_input,
                "%d-%m-%Y"
            ).strftime("%Y-%m-%d")

            hours = float(
                self.hours_entry.get().replace(",", ".")
            )

            income = float(
                self.income_entry.get().replace(",", ".")
            )

            km = float(
                self.km_entry.get().replace(",", ".")
            )

            consumption = float(
                self.consumption_entry.get().replace(",", ".")
            )

            fuel_price = float(
                self.fuel_price_entry.get().replace(",", ".")
            )

            other_expenses = float(
                self.other_expenses_entry.get().replace(",", ".")
            )

            if hours <= 0:
                raise ValueError

            if income < 0:
                raise ValueError

            if km <= 0:
                raise ValueError

            if consumption <= 0:
                raise ValueError

            if fuel_price < 0:
                raise ValueError

            if other_expenses < 0:
                raise ValueError

            settings = self.settings

            maintenance = settings[3] if settings else 0
            wear = settings[4] if settings else 0

            save_daily_record(
                daily_date,
                hours,
                income,
                km,
                consumption,
                self.fuel_type.get(),
                fuel_price,
                other_expenses,
                maintenance,
                wear
            )

            liters = km / consumption
            fuel_cost = liters * fuel_price
            result = income - fuel_cost - other_expenses

            self.preview.configure(
                text=(
                    f"Diária salva! | "
                    f"{liters:.2f} L consumidos | "
                    f"Combustível: R$ {fuel_cost:.2f} | "
                    f"Após combustível: R$ {result:.2f}"
                )
            )

            messagebox.showinfo(
                "Uber Finance",
                "Diária registrada com sucesso!"
            )

            if self.on_saved:
                self.on_saved()

        except (ValueError, TypeError):

            messagebox.showerror(
                "Dados inválidos",
                "Confira a data e os valores informados."
            )