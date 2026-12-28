
import customtkinter as ctk
from tkinter import messagebox
from datetime import date

from tkcalendar import DateEntry

from core.database import get_settings, save_work_session


class WorkSessionScreen(ctk.CTkFrame):

    def __init__(self, master, on_saved=None):
        super().__init__(master, fg_color="#10141D")

        self.on_saved = on_saved
        self.settings = get_settings()
        self.fuel_type = self.settings[1]

        self.create_interface()

    def create_interface(self):

        ctk.CTkLabel(
            self,
            text="Novo turno",
            font=("Segoe UI", 28, "bold"),
            text_color="white"
        ).pack(anchor="w", padx=35, pady=(30, 5))

        ctk.CTkLabel(
            self,
            text="Registre cada período de trabalho separadamente.",
            text_color="gray"
        ).pack(anchor="w", padx=35, pady=(0, 25))

        form = ctk.CTkFrame(self, fg_color="#171E2A")
        form.pack(fill="x", padx=35, pady=5)

        form.grid_columnconfigure((0, 1), weight=1)

        # Data com calendário
        ctk.CTkLabel(
            form,
            text="Data do turno",
            anchor="w"
        ).grid(
            row=0, column=0,
            padx=20, pady=(15, 5), sticky="ew"
        )

        self.date_entry = DateEntry(
            form,
            width=19,
            date_pattern="dd-mm-yyyy",
            background="#16A36A",
            foreground="white",
            borderwidth=0,
            year=date.today().year,
            month=date.today().month,
            day=date.today().day,
            font=("Segoe UI", 11)
        )

        self.date_entry.grid(
            row=1, column=0,
            padx=20, pady=(0, 5), sticky="ew"
        )

        self.start_entry = self.add_field(
            form, "Horário de início", 0, 1, "17:00"
        )

        self.end_entry = self.add_field(
            form, "Horário de término", 1, 0, "21:00"
        )

        self.income_entry = self.add_field(
            form, "Faturamento bruto (R$)", 1, 1
        )

        self.km_entry = self.add_field(
            form, "Quilômetros rodados", 2, 0
        )

        self.consumption_entry = self.add_field(
            form, "Consumo (km/L)", 2, 1,
            str(self.settings[0])
        )

        self.price_entry = self.add_field(
            form, "Preço combustível (R$/L)", 3, 0,
            str(self.settings[2])
        )

        self.expenses_entry = self.add_field(
            form, "Outras despesas (R$)", 3, 1, "0"
        )

        ctk.CTkLabel(
            form,
            text="Combustível",
            anchor="w"
        ).grid(
            row=8, column=0,
            padx=20, pady=(15, 5), sticky="ew"
        )

        fuel_frame = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        fuel_frame.grid(
            row=9, column=0,
            padx=20, pady=(0, 20), sticky="ew"
        )

        fuel_frame.grid_columnconfigure((0, 1), weight=1)

        self.ethanol_button = ctk.CTkButton(
            fuel_frame,
            text="Etanol",
            height=38,
            fg_color="#238B57",
            hover_color="#176B41",
            command=lambda: self.select_fuel("Etanol")
        )

        self.ethanol_button.grid(
            row=0, column=0, padx=(0, 5), sticky="ew"
        )

        self.gasoline_button = ctk.CTkButton(
            fuel_frame,
            text="Gasolina",
            height=38,
            fg_color="#C94343",
            hover_color="#A83232",
            command=lambda: self.select_fuel("Gasolina")
        )

        self.gasoline_button.grid(
            row=0, column=1, padx=(5, 0), sticky="ew"
        )

        self.update_fuel_buttons()

        ctk.CTkButton(
            self,
            text="Salvar turno",
            height=45,
            font=("Segoe UI", 15, "bold"),
            command=self.save
        ).pack(anchor="w", padx=35, pady=25)

    def select_fuel(self, fuel):
        self.fuel_type = fuel
        self.update_fuel_buttons()

    def update_fuel_buttons(self):

        if self.fuel_type == "Etanol":
            self.ethanol_button.configure(
                fg_color="#35C978",
                border_width=2,
                border_color="white"
            )

            self.gasoline_button.configure(
                fg_color="#692F35",
                border_width=0
            )

        else:
            self.ethanol_button.configure(
                fg_color="#23563D",
                border_width=0
            )

            self.gasoline_button.configure(
                fg_color="#E05252",
                border_width=2,
                border_color="white"
            )

    def add_field(self, parent, label, row, column, default=""):

        ctk.CTkLabel(
            parent,
            text=label,
            anchor="w"
        ).grid(
            row=row * 2, column=column,
            padx=20, pady=(15, 5), sticky="ew"
        )

        entry = ctk.CTkEntry(parent, height=38)

        entry.grid(
            row=row * 2 + 1, column=column,
            padx=20, pady=(0, 5), sticky="ew"
        )

        if default:
            entry.insert(0, default)

        return entry

    def number(self, entry):
        return float(entry.get().strip().replace(",", "."))

    def save(self):

        try:
            # Obtém a data diretamente do calendário
            session_date = self.date_entry.get_date().strftime(
                "%Y-%m-%d"
            )

            start_time = self.start_entry.get().strip()
            end_time = self.end_entry.get().strip()

            from datetime import datetime

            datetime.strptime(start_time, "%H:%M")
            datetime.strptime(end_time, "%H:%M")

            income = self.number(self.income_entry)
            km = self.number(self.km_entry)
            consumption = self.number(self.consumption_entry)
            price = self.number(self.price_entry)
            expenses = self.number(self.expenses_entry)

            if income < 0 or km <= 0 or consumption <= 0:
                raise ValueError(
                    "Faturamento não pode ser negativo. "
                    "KM e consumo precisam ser maiores que zero."
                )

            if price < 0 or expenses < 0:
                raise ValueError(
                    "Preço e despesas não podem ser negativos."
                )

            save_work_session(
                date=session_date,
                start_time=start_time,
                end_time=end_time,
                gross_income=income,
                km_driven=km,
                consumption=consumption,
                fuel_type=self.fuel_type,
                fuel_price=price,
                other_expenses=expenses,
                maintenance_per_km=self.settings[3],
                wear_per_km=self.settings[4]
            )

            messagebox.showinfo(
                "Sucesso",
                "Turno registrado com sucesso!"
            )

            if self.on_saved:
                self.on_saved()

        except ValueError as error:
            messagebox.showerror(
                "Dados inválidos",
                str(error) or "Verifique os valores preenchidos."
            )

        except Exception as error:
            messagebox.showerror(
                "Erro",
                f"Não foi possível salvar o turno:\n{error}"
            )
