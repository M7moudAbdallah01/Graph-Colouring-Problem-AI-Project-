import tkinter as tk

from GUI.Performance.plot_utils import draw_line_chart


class MAPerformancePage(tk.Frame):
    BG = "#111111"
    PANEL = "#1B1B1B"
    RED = "#E82445"
    WHITE = "#FFFFFF"
    GRAY = "#D0D0D0"
    MUTED = "#999999"

    def __init__(self, parent, result, graph_data, on_back=None):
        super().__init__(parent, bg=self.BG)
        self.result = result or {}
        self.graph_data = graph_data or {}
        self.on_back = on_back
        self.history = self.result.get("performance_history", []) or []
        self._resize_job = None
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=self.BG)
        header.pack(fill="x", padx=28, pady=(20, 14))

        tk.Label(
            header,
            text="MEMETIC ALGORITHM PERFORMANCE",
            font=("Arial", 19, "bold"),
            fg=self.WHITE,
            bg=self.BG
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Generation history from the selected run (no rerun is performed)",
            font=("Arial", 9),
            fg=self.GRAY,
            bg=self.BG
        ).pack(anchor="w", pady=(4, 0))

        stats = self.result.get("statistics", {}) or {}
        summary = tk.Frame(self, bg=self.PANEL)
        summary.pack(fill="x", padx=28, pady=(0, 12))

        details = [
            ("Vertices", self.graph_data.get("vertices", "-")),
            ("Edges", len(self.graph_data.get("edges", []))),
            ("Generations Recorded", len(self.history)),
            ("Population Size", stats.get("population_size", "-")),
            ("Mutation Rate", stats.get("mutation_rate", "-")),
            ("Crossover Rate", stats.get("crossover_rate", "-")),
            ("Parent Selection", stats.get("selection_method", "-")),
            ("Crossover Type", stats.get("crossover_type", "-")),
            ("Max Local Iterations", stats.get("local_steps", "-")),
            ("Mutation", stats.get("mutation_type", "-")),
            ("Survivors", stats.get("survivor_strategy", "-")),
            ("Retries", stats.get("retries", "-")),
            ("Local Search", "Disabled" if stats.get("local_steps") == 0 else "Enabled"),
        ]

        for index, (label, value) in enumerate(details):
            cell = tk.Frame(summary, bg=self.PANEL)
            cell.grid(row=index // 4, column=index % 4, padx=9, pady=8, sticky="w")

            tk.Label(
                cell,
                text=label.upper(),
                fg=self.MUTED,
                bg=self.PANEL,
                font=("Arial", 7, "bold")
            ).pack(anchor="w")

            tk.Label(
                cell,
                text=str(value),
                fg=self.WHITE,
                bg=self.PANEL,
                font=("Arial", 10, "bold")
            ).pack(anchor="w", pady=(3, 0))

        chart_panel = tk.Frame(self, bg=self.PANEL)
        chart_panel.pack(fill="both", expand=True, padx=28, pady=(0, 12))

        self.chart = tk.Canvas(
            chart_panel,
            bg="#151515",
            highlightthickness=0
        )
        self.chart.pack(fill="both", expand=True, padx=10, pady=10)
        self.chart.bind("<Configure>", self._on_chart_resize)
        self.after_idle(self._draw)

        footer = tk.Frame(self, bg=self.BG)
        footer.pack(fill="x", padx=28, pady=(0, 18))

        tk.Button(
            footer,
            text="← Back to Comparison",
            command=self._go_back,
            bg="#333333",
            fg=self.WHITE,
            activebackground="#444444",
            relief="flat",
            cursor="hand2",
            font=("Arial", 9, "bold"),
            padx=14,
            pady=8
        ).pack(side="right")

    def _on_chart_resize(self, _event=None):
        if self._resize_job is not None:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(180, self._draw)

    def _draw(self):
        self._resize_job = None
        if not self.winfo_exists() or not self.chart.winfo_exists():
            return

        draw_line_chart(
            self.chart,
            self.history,
            "Best Fitness by Generation",
            "Best Fitness"
        )

    def _go_back(self):
        if callable(self.on_back):
            self.on_back()
