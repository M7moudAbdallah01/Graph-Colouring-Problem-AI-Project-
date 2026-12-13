import math
import tkinter as tk


def compare_algorithms(results, edges=None):
    """Normalize algorithm results and calculate coloring conflicts."""

    if not isinstance(results, dict):
        raise TypeError("Results must be a dictionary.")

    edges = edges or []
    comparison = {}

    for algorithm, result in results.items():
        if not isinstance(result, dict):
            continue

        success = result.get("success", False)
        if not isinstance(success, bool):
            success = False

        chromatic_number = result.get("chromatic_number")
        execution_time = result.get("execution_time")

        valid_colors = (
            isinstance(chromatic_number, int)
            and not isinstance(chromatic_number, bool)
            and chromatic_number >= 0
        )

        valid_time = (
            isinstance(execution_time, (int, float))
            and not isinstance(execution_time, bool)
            and math.isfinite(execution_time)
            and execution_time >= 0
        )

        coloring = result.get("colors", {})
        conflicts = None

        if isinstance(coloring, dict) and success:
            conflicts = sum(
                1 for u, v in edges
                if u not in coloring or v not in coloring
                or coloring[u] == coloring[v]
            )

        comparison[algorithm] = {
            "success": success,
            "pending": result.get("pending", False),
            "chromatic_number": (
                chromatic_number if valid_colors else None
            ),
            "execution_time": (
                float(execution_time) if valid_time else None
            ),
            "colors": coloring if isinstance(coloring, dict) else {},
            "conflicts": conflicts,
            "statistics": result.get("statistics", {}),
            "display_name": result.get("display_name", algorithm),
            "parameters": result.get("_experiment_params", {}),
            "_algorithm": result.get("_algorithm", algorithm),
            "performance_history": list(result.get("performance_history", []) or [])
        }

    return comparison


def get_best_algorithm(comparison):
    """Prefer fewer colors, then lower execution time."""

    valid_results = []

    for algorithm, result in comparison.items():
        if not isinstance(result, dict) or not result.get("success", False):
            continue

        if result.get("conflicts") not in (None, 0):
            continue

        colors = result.get("chromatic_number")
        elapsed = result.get("execution_time")

        if (
            isinstance(colors, int)
            and not isinstance(colors, bool)
            and isinstance(elapsed, (int, float))
            and not isinstance(elapsed, bool)
            and math.isfinite(elapsed)
            and elapsed >= 0
        ):
            display_name = result.get("display_name", algorithm)
            valid_results.append((display_name, colors, elapsed))

    if not valid_results:
        return None

    name, colors, elapsed = min(
        valid_results,
        key=lambda item: (item[1], item[2])
    )

    return {
        "algorithm": name,
        "chromatic_number": colors,
        "execution_time": elapsed
    }


def get_comparison_summary(comparison):
    total = len(comparison)

    successful = sum(
        1 for result in comparison.values()
        if isinstance(result, dict)
        and result.get("success", False)
        and result.get("conflicts") in (None, 0)
    )

    return {
        "total_algorithms": total,
        "successful_algorithms": successful,
        "failed_algorithms": total - successful,
        "success_rate": successful / total * 100 if total else 0.0,
        "best_algorithm": get_best_algorithm(comparison)
    }


# ==========================================
# COMPARISON PAGE
# ==========================================

class ComparisonPage(tk.Frame):

    BG = "#111111"
    PANEL = "#1B1B1B"
    RED = "#E82445"
    LIGHT_RED = "#D63838"
    WHITE = "#FFFFFF"
    GRAY = "#D0D0D0"
    MUTED = "#999999"

    def __init__(
        self,
        parent,
        comparison,
        on_back=None,
        on_run_another=None,
        on_new_graph=None,
        graph_data=None,
        on_experiments=None,
        on_performance=None,
        on_execution_time_comparison=None
    ):
        super().__init__(parent, bg=self.BG)

        self.graph_data = graph_data or {}

        self.comparison = compare_algorithms(
            comparison or {},
            self.graph_data.get("edges", [])
        )

        self.on_back = on_back
        self.on_run_another = on_run_another
        self.on_new_graph = on_new_graph
        self.on_experiments = on_experiments
        self.on_performance = on_performance
        self.on_execution_time_comparison = on_execution_time_comparison

        self.canvas = None
        self.table_frame = None
        self.canvas_window = None

        self.create_widgets()

    # ==========================================
    # MAIN WIDGETS
    # ==========================================

    def create_widgets(self):

        # Fixed header
        header = tk.Frame(self, bg=self.BG)

        header.pack(
            fill="x",
            padx=30,
            pady=(22, 15)
        )

        tk.Label(
            header,
            text="ALGORITHMS COMPARISON",
            font=("Arial", 20, "bold"),
            fg=self.WHITE,
            bg=self.BG
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Compare the results of algorithms on the same graph",
            font=("Arial", 10),
            fg=self.GRAY,
            bg=self.BG
        ).pack(anchor="w", pady=(5, 0))

        # Main comparison panel
        panel = tk.Frame(
            self,
            bg=self.PANEL,
            highlightbackground="#333333",
            highlightthickness=1
        )

        panel.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(0, 12)
        )

        if self.comparison:

            # Scrollable experiments table
            self.create_scrollable_area(panel)

            # Best solution stays outside the scrollable area
            best = get_best_algorithm(self.comparison)

            if best is not None:
                self.create_best_solution(panel, best)

            # Fixed summary
            summary = get_comparison_summary(self.comparison)

            tk.Label(
                panel,
                text=(
                    f"Successful Runs: "
                    f"{summary['successful_algorithms']} / "
                    f"{summary['total_algorithms']}     "
                    f"Success Rate: {summary['success_rate']:.1f}%"
                ),
                font=("Arial", 9, "bold"),
                fg=self.GRAY,
                bg=self.PANEL
            ).pack(
                anchor="w",
                padx=18,
                pady=(5, 12)
            )

        else:

            tk.Label(
                panel,
                text="No comparison results available yet.",
                font=("Arial", 13, "bold"),
                fg=self.WHITE,
                bg=self.PANEL
            ).pack(pady=(75, 10))

            tk.Label(
                panel,
                text="Run another algorithm on the same graph to compare results.",
                font=("Arial", 10),
                fg=self.GRAY,
                bg=self.PANEL
            ).pack()

        # Independent fixed footer
        self.create_footer()

    # ==========================================
    # SCROLLABLE AREA
    # ==========================================

    def create_scrollable_area(self, parent):

        # This frame contains ONLY the experiments table
        scroll_frame = tk.Frame(
            parent,
            bg=self.PANEL
        )

        scroll_frame.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        # Canvas
        self.canvas = tk.Canvas(
            scroll_frame,
            bg=self.PANEL,
            highlightthickness=0,
            bd=0
        )

        self.canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        # Vertical scrollbar
        scrollbar = tk.Scrollbar(
            scroll_frame,
            orient="vertical",
            command=self.canvas.yview
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.canvas.configure(
            yscrollcommand=scrollbar.set
        )

        # Table content
        self.table_frame = tk.Frame(
            self.canvas,
            bg=self.PANEL
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.table_frame,
            anchor="nw"
        )

        # Update scroll area when table size changes
        self.table_frame.bind(
            "<Configure>",
            self.update_scroll_region
        )

        # Keep table width equal to canvas width
        self.canvas.bind(
            "<Configure>",
            self.update_canvas_width
        )

        # Create experiments table
        self.create_comparison_table(self.table_frame)

        # Mouse wheel support
        self.canvas.bind(
            "<Enter>",
            self.bind_mousewheel
        )

        self.canvas.bind(
            "<Leave>",
            self.unbind_mousewheel
        )

        self.table_frame.bind(
            "<Enter>",
            self.bind_mousewheel
        )

        self.table_frame.bind(
            "<Leave>",
            self.unbind_mousewheel
        )

    # ==========================================
    # SCROLLBAR FUNCTIONS
    # ==========================================

    def update_scroll_region(self, event=None):

        if self.canvas is not None:
            self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )

    def update_canvas_width(self, event):

        if self.canvas is not None:
            self.canvas.itemconfigure(
                self.canvas_window,
                width=event.width
            )

    def bind_mousewheel(self, event=None):

        self.bind_all(
            "<MouseWheel>",
            self.on_mousewheel
        )

        # Linux mouse wheel support
        self.bind_all(
            "<Button-4>",
            self.on_mousewheel_linux
        )

        self.bind_all(
            "<Button-5>",
            self.on_mousewheel_linux
        )

    def unbind_mousewheel(self, event=None):

        self.unbind_all("<MouseWheel>")
        self.unbind_all("<Button-4>")
        self.unbind_all("<Button-5>")

    def on_mousewheel(self, event):

        if self.canvas is None:
            return

        # Windows mouse wheel
        if event.delta:
            self.canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units"
            )

    def on_mousewheel_linux(self, event):

        if self.canvas is None:
            return

        if event.num == 4:
            self.canvas.yview_scroll(-1, "units")

        elif event.num == 5:
            self.canvas.yview_scroll(1, "units")

    # ==========================================
    # COMPARISON TABLE
    # ==========================================

    def create_comparison_table(self, parent):

        table = tk.Frame(
            parent,
            bg=self.PANEL
        )

        table.pack(
            fill="x",
            padx=18,
            pady=(15, 10)
        )

        columns = [
            ("Experiment", 22),
            ("Configuration", 30),
            ("Status", 10),
            ("Colors", 8),
            ("Conflicts", 9),
            ("Execution Time", 14),
            ("Performance", 12)
        ]

        for column, (title, weight) in enumerate(columns):

            table.grid_columnconfigure(
                column,
                weight=weight
            )

            tk.Label(
                table,
                text=title,
                font=("Arial", 9, "bold"),
                fg=self.RED,
                bg=self.PANEL,
                anchor="w"
            ).grid(
                row=0,
                column=column,
                sticky="ew",
                padx=5,
                pady=(0, 12)
            )

        for row_index, (run_key, result) in enumerate(
            self.comparison.items(),
            start=1
        ):

            if not isinstance(result, dict):
                continue

            success = result.get("success", False)
            chromatic_number = result.get("chromatic_number")
            execution_time = result.get("execution_time")
            pending = result.get("pending", False)
            conflicts = result.get("conflicts", "-")

            if success:
                status = "Success"
            elif pending:
                status = "Pending"
            else:
                status = "Failed"

            display_name = result.get(
                "display_name",
                run_key
            )

            # Show actual experiment parameters
            parameters = result.get("parameters", {})

            if parameters:

                configuration = " | ".join(
                    f"{str(key).replace('_', ' ').title()}: {value}"
                    for key, value in parameters.items()
                )

            else:

                statistics = result.get("statistics", {})

                if statistics:
                    configuration = " | ".join(
                        f"{str(key).replace('_', ' ').title()}: {value}"
                        for key, value in statistics.items()
                    )
                else:
                    configuration = "-"

            colors = (
                str(chromatic_number)
                if success and chromatic_number is not None
                else "-"
            )

            try:
                execution_text = f"{float(execution_time):.6f} s"
            except (TypeError, ValueError):
                execution_text = "-"

            values = [
                display_name,
                configuration,
                status,
                colors,
                str(conflicts),
                execution_text
            ]

            for column, value in enumerate(values):

                color = self.WHITE

                if column == 2:
                    if success:
                        color = "#55CC88"
                    elif pending:
                        color = self.MUTED
                    else:
                        color = self.RED

                tk.Label(
                    table,
                    text=value,
                    font=("Arial", 8),
                    fg=color,
                    bg=self.PANEL,
                    anchor="w",
                    justify="left",
                    wraplength=250 if column == 1 else 190
                ).grid(
                    row=row_index,
                    column=column,
                    sticky="ew",
                    padx=5,
                    pady=10
                )

            algorithm_name = result.get("_algorithm", run_key)
            has_history = bool(result.get("performance_history"))
            if algorithm_name in ("Genetic Algorithm", "Memetic Algorithm") and has_history:
                tk.Button(
                    table,
                    text="View Plot",
                    command=lambda item=result, name=algorithm_name: (
                        self.on_performance(name, item)
                        if callable(self.on_performance) else None
                    ),
                    bg="#333333",
                    fg=self.WHITE,
                    activebackground="#444444",
                    activeforeground=self.WHITE,
                    relief="flat",
                    cursor="hand2",
                    font=("Arial", 8, "bold"),
                    padx=7,
                    pady=4
                ).grid(row=row_index, column=6, padx=4, pady=6, sticky="ew")
            else:
                tk.Label(table, text="—", font=("Arial", 8),
                         fg=self.MUTED, bg=self.PANEL).grid(
                    row=row_index, column=6, padx=4, pady=10, sticky="ew"
                )

            # Row separator
            tk.Frame(
                table,
                bg="#333333",
                height=1
            ).grid(
                row=row_index + 1,
                column=0,
                columnspan=len(columns) + 1,
                sticky="ew",
                pady=(0, 5)
            )

    # ==========================================
    # BEST SOLUTION
    # ==========================================

    def create_best_solution(self, parent, best):

        best_frame = tk.Frame(
            parent,
            bg="#252525",
            highlightbackground="#55CC88",
            highlightthickness=2
        )

        best_frame.pack(
            fill="x",
            padx=18,
            pady=(5, 10)
        )

        tk.Label(
            best_frame,
            text="★  BEST SOLUTION",
            font=("Arial", 10, "bold"),
            fg="#55CC88",
            bg="#252525"
        ).pack(
            anchor="w",
            padx=15,
            pady=(10, 5)
        )

        tk.Label(
            best_frame,
            text=best["algorithm"],
            font=("Arial", 14, "bold"),
            fg=self.WHITE,
            bg="#252525"
        ).pack(
            anchor="w",
            padx=15
        )

        tk.Label(
            best_frame,
            text=(
                f"Colors: {best['chromatic_number']}     "
                f"Conflicts: 0     "
                f"Execution Time: {best['execution_time']:.6f} s"
            ),
            font=("Arial", 9),
            fg=self.GRAY,
            bg="#252525"
        ).pack(
            anchor="w",
            padx=15,
            pady=(5, 10)
        )

    # ==========================================
    # FOOTER BUTTONS
    # ==========================================

    def create_footer(self):

        # Separate footer box outside the comparison panel
        footer_box = tk.Frame(
            self,
            bg="#1B1B1B",
            highlightbackground="#444444",
            highlightthickness=1
        )

        footer_box.pack(
            fill="x",
            padx=30,
            pady=(0, 15)
        )

        footer = tk.Frame(
            footer_box,
            bg="#1B1B1B"
        )

        footer.pack(
            fill="x",
            padx=15,
            pady=10
        )

        tk.Button(
            footer,
            text="Back to Results",
            command=self.go_back,
            bg="#333333",
            fg=self.WHITE,
            activebackground="#444444",
            activeforeground=self.WHITE,
            font=("Arial", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=8
        ).pack(side="left")

        tk.Button(
            footer,
            text="New Graph",
            command=self.go_new_graph,
            bg="#333333",
            fg=self.WHITE,
            activebackground="#444444",
            activeforeground=self.WHITE,
            font=("Arial", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=8
        ).pack(side="right")

        tk.Button(
            footer,
            text="Execution Time Comparison",
            command=self.go_execution_time_comparison,
            bg=self.RED,
            fg=self.WHITE,
            activebackground=self.LIGHT_RED,
            activeforeground=self.WHITE,
            font=("Arial", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=8
        ).pack(side="right", padx=10)

        tk.Button(
            footer,
            text="MA Experiments",
            command=lambda: self.go_experiments("Memetic Algorithm"),
            bg="#3A3A3A",
            fg=self.WHITE,
            activebackground="#4A4A4A",
            activeforeground=self.WHITE,
            font=("Arial", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=8
        ).pack(side="right", padx=10)

        tk.Button(
            footer,
            text="GA Experiments",
            command=lambda: self.go_experiments("Genetic Algorithm"),
            bg="#3A3A3A",
            fg=self.WHITE,
            activebackground="#4A4A4A",
            activeforeground=self.WHITE,
            font=("Arial", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=8
        ).pack(
            side="right",
            padx=10
        )

        tk.Button(
            footer,
            text="Run Another Algorithm",
            command=self.go_run_another,
            bg=self.RED,
            fg=self.WHITE,
            activebackground=self.LIGHT_RED,
            activeforeground=self.WHITE,
            font=("Arial", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=8
        ).pack(
            side="right",
            padx=10
        )

    # ==========================================
    # NAVIGATION
    # ==========================================

    def go_back(self):

        if self.on_back:
            self.on_back()

    def go_run_another(self):

        if self.on_run_another:
            self.on_run_another()

    def go_new_graph(self):

        if self.on_new_graph:
            self.on_new_graph()

    def go_experiments(self, algorithm="Genetic Algorithm"):

        if self.on_experiments:
            self.on_experiments(algorithm)

    def go_execution_time_comparison(self):

        if callable(self.on_execution_time_comparison):
            self.on_execution_time_comparison()
