

import customtkinter as ctk

from screens.dashboard import Dashboard
from screens.settings import SettingsScreen
from screens.history import HistoryScreen
from screens.work_session import WorkSessionScreen
from screens.reports import ReportsScreen

from core.database import initialize_database


class UberFinanceApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Driver Finance Assistance")
        self.geometry("1200x750")
        self.minsize(1000, 650)

        # Aparência acompanha o Windows
        ctk.set_appearance_mode("system")
        ctk.set_default_color_theme("green")

        self.create_layout()
        self.show_dashboard()

    def create_layout(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=220,
            fg_color=("#E7EBF0", "#171E2A"),
            corner_radius=0
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="DRIVER FINANCE",
            font=("Segoe UI", 21, "bold"),
            text_color=("#159957", "#35D07F")
        ).pack(pady=(35, 45))

        buttons = [
            ("Visão geral", self.show_dashboard),
            ("Novo turno", self.show_work_session),
            ("Histórico", self.show_history),
            ("Relatórios", self.show_reports),
            ("Configurações", self.show_settings)
        ]

        for label, command in buttons:
            ctk.CTkButton(
                self.sidebar,
                text=label,
                command=command
            ).pack(fill="x", padx=15, pady=7)

        self.content = ctk.CTkFrame(
            self,
            fg_color=("#F2F4F7", "#10141D"),
            corner_radius=0
        )
        self.content.pack(side="right", fill="both", expand=True)

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def show_dashboard(self):
        self.clear_content()
        Dashboard(self.content).pack(fill="both", expand=True)

    def show_settings(self):
        self.clear_content()
        SettingsScreen(self.content).pack(fill="both", expand=True)

    def show_work_session(self):
        self.clear_content()
        WorkSessionScreen(
            self.content,
            on_saved=self.show_dashboard
        ).pack(fill="both", expand=True)

    def show_history(self):
        self.clear_content()
        HistoryScreen(self.content).pack(fill="both", expand=True)

    def show_reports(self):
        self.clear_content()
        ReportsScreen(self.content).pack(fill="both", expand=True)


if __name__ == "__main__":
    initialize_database()

    app = UberFinanceApp()
    app.mainloop()
