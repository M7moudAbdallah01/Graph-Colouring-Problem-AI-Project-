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
            "chromatic_number": chromatic_number if valid_colors else None,
            "execution_time": float(execution_time) if valid_time else None,
            "colors": coloring if isinstance(coloring, dict) else {},
            "conflicts": conflicts,
            "statistics": result.get("statistics", {})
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
            isinstance(colors, int) and not isinstance(colors, bool)
            and isinstance(elapsed, (int, float))
            and not isinstance(elapsed, bool)
            and math.isfinite(elapsed) and elapsed >= 0
        ):
            valid_results.append((algorithm, colors, elapsed))

    if not valid_results:
        return None

    name, colors, elapsed = min(valid_results, key=lambda item: (item[1], item[2]))
    return {
        "algorithm": name,
        "chromatic_number": colors,
        "execution_time": elapsed
    }


def get_comparison_summary(comparison):
    total = len(comparison)
    successful = sum(
        1 for result in comparison.values()
        if isinstance(result, dict) and result.get("success", False)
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
        graph_data=None
    ):
        super().__init__(parent, bg=self.BG)

        self.graph_data = graph_data or {}
        self.comparison = compare_algorithms(
            comparison or {},
            self.graph_data.get('edges', [])
        )
        self.on_back = on_back
        self.on_run_another = on_run_another
        self.on_new_graph = on_new_graph

        self.create_widgets()

    def create_widgets(self):

        # Header
        header = tk.Frame(self, bg=self.BG)
        header.pack(fill="x", padx=30, pady=(22, 15))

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

        # Main panel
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
            pady=(0, 15)
        )

        if not self.comparison:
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

        else:
            self.create_comparison_table(panel)

            summary = get_comparison_summary(self.comparison)

            tk.Label(
                panel,
                text=(
                    f"Successful Algorithms: "
                    f"{summary['successful_algorithms']} / "
                    f"{summary['total_algorithms']}     "
                    f"Success Rate: {summary['success_rate']:.1f}%"
                ),
                font=("Arial", 9, "bold"),
                fg=self.GRAY,
                bg=self.PANEL
            ).pack(anchor="w", padx=18, pady=(5, 10))

        # Footer buttons
        footer = tk.Frame(self, bg=self.BG)
        footer.pack(fill="x", padx=30, pady=(0, 20))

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
        ).pack(side="right", padx=10)

    def create_comparison_table(self, parent):

        table = tk.Frame(parent, bg=self.PANEL)
        table.pack(fill="x", padx=18, pady=(20, 10))

        columns = [
            ("Algorithm", 24),
            ("Status", 12),
            ("Colors", 10),
            ("Conflicts", 10),
            ("Execution Time", 18)
        ]

        for column, (title, width) in enumerate(columns):
            table.grid_columnconfigure(column, weight=width)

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

        best = get_best_algorithm(self.comparison)

        for algorithm, result in self.comparison.items():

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

            colors = (
                str(chromatic_number)
                if success and chromatic_number is not None
                else "-"
            )

            try:
                execution_text = f"{float(execution_time):.6f} s"
            except (TypeError, ValueError):
                execution_text = "-"

            row = 1 + list(self.comparison.keys()).index(algorithm)

            values = [
                algorithm,
                status,
                colors,
                str(conflicts),
                execution_text
            ]

            for column, value in enumerate(values):

                color = self.WHITE

                if column == 1:
                    if success:
                        color = "#55CC88"
                    elif pending:
                        color = self.MUTED
                    else:
                        color = self.RED

                tk.Label(
                    table,
                    text=value,
                    font=("Arial", 9),
                    fg=color,
                    bg=self.PANEL,
                    anchor="w"
                ).grid(
                    row=row,
                    column=column,
                    sticky="ew",
                    padx=5,
                    pady=12
                )

            tk.Frame(
                table,
                bg="#333333",
                height=1
            ).grid(
                row=row + 1,
                column=0,
                columnspan=5,
                sticky="ew",
                pady=(0, 5)
            )

        if best is None:
            return

        best_frame = tk.Frame(
            parent,
            bg="#252525",
            highlightbackground="#55CC88",
            highlightthickness=2
        )
        best_frame.pack(
            fill="x",
            padx=18,
            pady=(25, 10)
        )

        tk.Label(
            best_frame,
            text="★  BEST SOLUTION",
            font=("Arial", 10, "bold"),
            fg="#55CC88",
            bg="#252525"
        ).pack(anchor="w", padx=15, pady=(12, 5))

        tk.Label(
            best_frame,
            text=best["algorithm"],
            font=("Arial", 14, "bold"),
            fg=self.WHITE,
            bg="#252525"
        ).pack(anchor="w", padx=15)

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
        ).pack(anchor="w", padx=15, pady=(5, 12))

    def go_back(self):
        if self.on_back:
            self.on_back()

    def go_run_another(self):
        if self.on_run_another:
            self.on_run_another()

    def go_new_graph(self):
        if self.on_new_graph:
            self.on_new_graph()


