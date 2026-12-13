import threading
import tkinter as tk
from tkinter import messagebox, ttk

from Algorithms.genetic_experiments import run_parameter_experiment as run_ga_parameter_experiment
from Algorithms.memetic_experiments import run_parameter_experiment as run_ma_parameter_experiment
from GUI.Performance.plot_utils import draw_experiment_chart


class ExperimentsPage(tk.Frame):
    """GUI for repeated GA or MA parameter experiments."""

    BG = "#111111"
    PANEL = "#1B1B1B"
    RED = "#E82445"
    WHITE = "#FFFFFF"
    GRAY = "#D0D0D0"
    MUTED = "#999999"

    GA_PARAMETER_OPTIONS = {
        "Population Size": ("population_size", "10, 20, 50, 100"),
        "Mutation Rate": ("mutation_rate", "0.01, 0.05, 0.1, 0.2"),
        "Crossover Rate": ("crossover_rate", "0.6, 0.7, 0.8, 0.9"),
        "Max Generations": ("max_generations", "50, 100, 150, 200"),
    }
    MA_PARAMETER_OPTIONS = {
        **GA_PARAMETER_OPTIONS,
        "Max Local Iterations": ("max_local_iterations", "10, 25, 50, 100"),
    }

    def __init__(self, parent, graph_data, on_back=None, algorithm="Genetic Algorithm"):
        super().__init__(parent, bg=self.BG)
        self.graph_data = graph_data or {}
        self.on_back = on_back
        if algorithm not in ("Genetic Algorithm", "Memetic Algorithm"):
            raise ValueError(f"Unsupported experiments algorithm: {algorithm}")
        self.algorithm = algorithm
        self.parameter_options = (
            self.MA_PARAMETER_OPTIONS if algorithm == "Memetic Algorithm"
            else self.GA_PARAMETER_OPTIONS
        )
        self.parameter_var = tk.StringVar(value="Population Size")
        self.values_var = tk.StringVar(value="10, 20, 50, 100")
        self.runs_var = tk.StringVar(value="3")
        self.metric_var = tk.StringVar(value="avg_time")
        self.status_var = tk.StringVar(value="Ready")
        self.run_button = None
        self.back_button = None
        self.tree = None
        self.plot_container = None
        self.plot_widget = None
        self.last_results = None
        self.last_parameter = None
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=self.BG)
        header.pack(fill="x", padx=28, pady=(18, 12))

        header_top = tk.Frame(header, bg=self.BG)
        header_top.pack(fill="x")

        tk.Label(
            header_top, text=f"{'GA' if self.algorithm == 'Genetic Algorithm' else 'MA'} EXPERIMENTS",
            font=("Arial", 21, "bold"), fg=self.WHITE, bg=self.BG
        ).pack(side="left", anchor="w")

        self.back_button = tk.Button(
            header_top, text="Back to Comparison", command=self._go_back,
            bg="#333333", fg=self.WHITE, activebackground="#444444",
            activeforeground=self.WHITE, relief="flat", cursor="hand2",
            font=("Arial", 9, "bold"), padx=12, pady=8
        )
        self.back_button.pack(side="right")

        tk.Label(
            header,
            text="Compare parameter configurations on the current graph",
            font=("Arial", 9), fg=self.GRAY, bg=self.BG
        ).pack(anchor="w", pady=(4, 0))

        summary = tk.Frame(self, bg=self.PANEL)
        summary.pack(fill="x", padx=28, pady=(0, 12))
        tk.Label(
            summary,
            text=(
                f"CURRENT GRAPH     Vertices: {self.graph_data.get('vertices', 0)}"
                f"     |     Edges: {len(self.graph_data.get('edges', []))}"
            ),
            font=("Arial", 10, "bold"), fg=self.WHITE, bg=self.PANEL
        ).pack(anchor="w", padx=14, pady=11)

        controls = tk.Frame(self, bg=self.PANEL)
        controls.pack(fill="x", padx=28, pady=(0, 12))

        tk.Label(
            controls, text="Parameter", fg=self.GRAY, bg=self.PANEL,
            font=("Arial", 9, "bold")
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(12, 4))
        parameter_box = ttk.Combobox(
            controls, textvariable=self.parameter_var,
            values=list(self.parameter_options), state="readonly", width=24
        )
        parameter_box.grid(row=1, column=0, sticky="w", padx=12, pady=(0, 12))
        parameter_box.bind("<<ComboboxSelected>>", self._on_parameter_changed)

        tk.Label(
            controls, text="Values (comma separated)", fg=self.GRAY, bg=self.PANEL,
            font=("Arial", 9, "bold")
        ).grid(row=0, column=1, sticky="w", padx=12, pady=(12, 4))
        tk.Entry(
            controls, textvariable=self.values_var, width=34,
            bg="#292929", fg=self.WHITE, insertbackground=self.WHITE,
            relief="flat"
        ).grid(row=1, column=1, sticky="w", padx=12, pady=(0, 12), ipady=7)

        tk.Label(
            controls, text="Runs per configuration", fg=self.GRAY, bg=self.PANEL,
            font=("Arial", 9, "bold")
        ).grid(row=0, column=2, sticky="w", padx=12, pady=(12, 4))
        tk.Entry(
            controls, textvariable=self.runs_var, width=10,
            bg="#292929", fg=self.WHITE, insertbackground=self.WHITE,
            relief="flat"
        ).grid(row=1, column=2, sticky="w", padx=12, pady=(0, 12), ipady=7)

        self.run_button = tk.Button(
            controls, text="Run Experiments", command=self._start_experiment,
            bg=self.RED, fg=self.WHITE, activebackground="#D63838",
            activeforeground=self.WHITE, relief="flat", cursor="hand2",
            font=("Arial", 9, "bold"), padx=14, pady=8
        )
        self.run_button.grid(row=1, column=3, padx=12, pady=(0, 12))
        controls.grid_columnconfigure(1, weight=1)

        results_panel = tk.Frame(self, bg=self.PANEL)
        results_panel.pack(fill="both", expand=True, padx=28, pady=(0, 10))
        tk.Label(
            results_panel, text="EXPERIMENT RESULTS",
            font=("Arial", 10, "bold"), fg=self.RED, bg=self.PANEL
        ).pack(anchor="w", padx=12, pady=(10, 6))

        style = ttk.Style(self)
        style.configure(
            "Experiments.Treeview", background="#222222",
            foreground=self.WHITE, fieldbackground="#222222", rowheight=27
        )
        style.configure(
            "Experiments.Treeview.Heading", background="#303030",
            foreground=self.RED, font=("Arial", 9, "bold")
        )
        columns = ("value", "success", "best", "average", "time", "generations")
        self.tree = ttk.Treeview(
            results_panel, columns=columns, show="headings",
            height=6, style="Experiments.Treeview"
        )
        headings = {
            "value": "Parameter Value",
            "success": "Successful Runs",
            "best": "Best Colors",
            "average": "Average Colors",
            "time": "Average Time (s)",
            "generations": "Average Generations",
        }
        widths = {
            "value": 140, "success": 130, "best": 100,
            "average": 120, "time": 130, "generations": 150
        }
        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column], anchor="center")
        self.tree.pack(fill="x", padx=12, pady=(0, 8))

        plot_controls = tk.Frame(results_panel, bg=self.PANEL)
        plot_controls.pack(fill="x", padx=12, pady=(2, 4))
        tk.Label(
            plot_controls, text="Plot metric:", fg=self.GRAY,
            bg=self.PANEL, font=("Arial", 9, "bold")
        ).pack(side="left", padx=(0, 8))
        metric_box = ttk.Combobox(
            plot_controls, textvariable=self.metric_var,
            values=("avg_time", "best_colors", "avg_colors", "avg_generations"),
            state="readonly", width=20
        )
        metric_box.pack(side="left")
        metric_box.bind("<<ComboboxSelected>>", self._on_metric_changed)

        self.plot_container = tk.Frame(results_panel, bg="#151515", height=280)
        self.plot_container.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        self.plot_container.pack_propagate(False)

        footer = tk.Frame(self, bg=self.BG)
        footer.pack(fill="x", padx=28, pady=(0, 16))
        tk.Label(
            footer, textvariable=self.status_var, fg=self.MUTED,
            bg=self.BG, font=("Arial", 9)
        ).pack(side="left")

    def _on_parameter_changed(self, _event=None):
        _key, suggested = self.parameter_options[self.parameter_var.get()]
        self.values_var.set(suggested)

    def _parse_values(self, parameter):
        raw_values = [
            item.strip() for item in self.values_var.get().split(",")
            if item.strip()
        ]
        if not raw_values:
            raise ValueError("Enter at least one parameter value.")
        if len(raw_values) > 8:
            raise ValueError("Use no more than 8 configurations in one experiment.")

        try:
            if parameter in ("population_size", "max_generations", "max_local_iterations"):
                values = [int(value) for value in raw_values]
                minimum = 3 if parameter == "population_size" else 1
                if any(value < minimum for value in values):
                    raise ValueError(
                        "Population Size must be at least 3; Generations and Local Search Iterations must be at least 1."
                    )
            else:
                values = [float(value) for value in raw_values]
                if any(value < 0 or value > 1 for value in values):
                    raise ValueError(
                        "Mutation and Crossover Rates must be between 0 and 1."
                    )
        except ValueError as error:
            if str(error).startswith(("Population Size", "Mutation and Crossover")):
                raise
            raise ValueError("Enter valid numeric values separated by commas.") from error

        return values

    def _start_experiment(self):
        try:
            label = self.parameter_var.get()
            parameter, _suggested = self.parameter_options[label]
            values = self._parse_values(parameter)
            runs = int(self.runs_var.get())
            if runs < 1 or runs > 20:
                raise ValueError("Runs per configuration must be between 1 and 20.")
            if self.graph_data.get("vertices", 0) < 1:
                raise ValueError("The current graph is empty or invalid.")
        except (ValueError, TypeError) as error:
            messagebox.showerror(
                "Invalid Experiment Settings", str(error), parent=self
            )
            return

        self.run_button.configure(state="disabled")
        self.back_button.configure(state="disabled")
        self.status_var.set("Running experiments... please wait.")
        self.tree.delete(*self.tree.get_children())
        for child in self.plot_container.winfo_children():
            child.destroy()

        graph = {
            "vertices": self.graph_data["vertices"],
            "edges": list(self.graph_data.get("edges", [])),
        }
        thread = threading.Thread(
            target=self._run_worker,
            args=(graph, parameter, values, runs),
            daemon=True,
        )
        thread.start()

    def _run_worker(self, graph, parameter, values, runs):
        try:
            experiment_runner = (
                run_ma_parameter_experiment
                if self.algorithm == "Memetic Algorithm"
                else run_ga_parameter_experiment
            )
            results = experiment_runner(
                num_nodes=graph["vertices"],
                edges=graph["edges"],
                parameter=parameter,
                values=values,
                runs=runs,
            )
            self.after(
                0, lambda: self._show_results(results, parameter, runs)
            )
        except Exception as error:
            self.after(0, lambda message=str(error): self._show_error(message))

    def _show_error(self, message):
        self.run_button.configure(state="normal")
        self.back_button.configure(state="normal")
        self.status_var.set("Experiment failed.")
        messagebox.showerror("Experiment Error", message, parent=self)

    def _show_results(self, results, parameter, runs):
        self.run_button.configure(state="normal")
        self.back_button.configure(state="normal")
        self.last_results = results
        self.last_parameter = parameter

        for item in results:
            best = item["best_colors"] if item["best_colors"] is not None else "-"
            average = (
                f"{item['avg_colors']:.2f}"
                if item["avg_colors"] is not None else "-"
            )
            avg_time = (
                f"{item['avg_time']:.4f}"
                if item["avg_time"] is not None else "-"
            )
            avg_generations = (
                f"{item['avg_generations']:.1f}"
                if item["avg_generations"] is not None else "-"
            )
            self.tree.insert(
                "", "end",
                values=(
                    item["value"], f"{item['successful_runs']}/{runs}",
                    best, average, avg_time, avg_generations
                ),
            )

        self._draw_chart()
        self.status_var.set(
            f"Completed {len(results)} configurations × {runs} runs. "
            "Results are for the current graph."
        )

    def _draw_chart(self):
        if self.last_results is None:
            return
        self.plot_widget = draw_experiment_chart(
            self.plot_container,
            self.last_results,
            self.last_parameter,
            metric=self.metric_var.get(),
        )

    def _on_metric_changed(self, _event=None):
        if self.last_results is not None:
            self._draw_chart()

    def _go_back(self):
        if self.on_back:
            self.on_back()
