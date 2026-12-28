
import customtkinter as ctk
from tkinter import messagebox

from core.database import get_settings, save_settings


class SettingsScreen(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="#10141D")

        self.create_interface()
        self.load_settings()

    def create_interface(self):

        ctk.CTkLabel(
            self,
            text="Configurações",
            font=("Segoe UI", 26, "bold"),
            text_color="white"
        ).pack(anchor="w", padx=35, pady=(30, 5))

        ctk.CTkLabel(
            self,
            text="Gerencie os custos e o consumo do seu veículo.",
            font=("Segoe UI", 13),
            text_color="#8993A4"
        ).pack(anchor="w", padx=35, pady=(0, 25))

        form = ctk.CTkFrame(
            self,
            fg_color="#1A2230",
            corner_radius=14
        )
        form.pack(fill="x", padx=35, pady=10)

        form.grid_columnconfigure(0, weight=1)

        self.consumption = self.create_field(
            form, "Consumo médio (KM/L)", 0
        )

        ctk.CTkLabel(
            form,
            text="Tipo de combustível",
            text_color="#D0D5DD",
            font=("Segoe UI", 13)
        ).grid(
            row=2, column=0,
            padx=25, pady=(15, 5),
            sticky="w"
        )

        self.fuel_type = ctk.CTkOptionMenu(
            form,
            values=["Etanol", "Gasolina"],
            width=250,
            height=38,
            fg_color="#35D07F",
            button_color="#35D07F",
            button_hover_color="#28A967",
            text_color="#10141D",
            dropdown_fg_color="#1A2230",
            dropdown_text_color="white",
            command=self.update_fuel_color
        )

        self.fuel_type.grid(
            row=3, column=0,
            padx=25, pady=5,
            sticky="w"
        )

        self.fuel_price = self.create_field(
            form, "Preço do combustível (R$/L)", 4
        )

        self.maintenance = self.create_field(
            form, "Manutenção (R$/KM)", 6
        )

        self.wear = self.create_field(
            form, "Desgaste e depreciação (R$/KM)", 8
        )

        ctk.CTkButton(
            self,
            text="SALVAR CONFIGURAÇÕES",
            height=45,
            width=250,
            fg_color="#16A36A",
            hover_color="#128454",
            font=("Segoe UI", 13, "bold"),
            command=self.save
        ).pack(anchor="w", padx=35, pady=25)

    def create_field(self, parent, label, row):

        ctk.CTkLabel(
            parent,
            text=label,
            text_color="#D0D5DD",
            font=("Segoe UI", 13)
        ).grid(
            row=row, column=0,
            padx=25, pady=(15, 5),
            sticky="w"
        )

        entry = ctk.CTkEntry(
            parent,
            width=250,
            height=38,
            placeholder_text="Digite o valor"
        )

        entry.grid(
            row=row + 1, column=0,
            padx=25, pady=5,
            sticky="w"
        )

        return entry

    def update_fuel_color(self, choice):

        if choice == "Etanol":
            self.fuel_type.configure(
                fg_color="#35D07F",
                button_color="#35D07F",
                button_hover_color="#28A967",
                text_color="#10141D"
            )

        else:
            self.fuel_type.configure(
                fg_color="#E05252",
                button_color="#E05252",
                button_hover_color="#B83232",
                text_color="white"
            )

    def load_settings(self):

        settings = get_settings()

        if settings:
            consumption, fuel_type, fuel_price, maintenance, wear = settings

            self.consumption.insert(0, str(consumption))
            self.fuel_type.set(fuel_type)
            self.update_fuel_color(fuel_type)

            self.fuel_price.insert(0, str(fuel_price))
            self.maintenance.insert(0, str(maintenance))
            self.wear.insert(0, str(wear))

    def save(self):

        try:
            consumption = float(self.consumption.get().replace(",", "."))
            fuel_price = float(self.fuel_price.get().replace(",", "."))
            maintenance = float(self.maintenance.get().replace(",", "."))
            wear = float(self.wear.get().replace(",", "."))

            if consumption <= 0 or min(fuel_price, maintenance, wear) < 0:
                raise ValueError

            save_settings(
                consumption,
                self.fuel_type.get(),
                fuel_price,
                maintenance,
                wear
            )

            messagebox.showinfo(
                "Uber Finance",
                "Configurações salvas com sucesso!"
            )

        except ValueError:
            messagebox.showerror(
                "Erro",
                "Verifique os valores informados."
            )
