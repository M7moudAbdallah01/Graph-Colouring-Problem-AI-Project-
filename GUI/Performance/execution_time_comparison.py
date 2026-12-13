import math
import tkinter as tk


class ExecutionTimeComparisonPage(tk.Frame):
    BG = "#111111"
    PANEL = "#1B1B1B"
    RED = "#E82445"
    WHITE = "#FFFFFF"
    GRAY = "#D0D0D0"
    MUTED = "#999999"
    GRID = "#343434"

    def __init__(self, parent, comparison, on_back=None):
        super().__init__(parent, bg=self.BG)
        self.comparison = comparison or {}
        self.on_back = on_back
        self.chart = None
        self._resize_job = None
        self._build_ui()

    def _get_executed_algorithms(self):
        """Use only table entries that have a measured execution time.

        Pending entries and entries without a valid measured time are omitted.
        A failed run is still included when it has a measured execution time.
        """
        entries = []
        for key, result in self.comparison.items():
            if not isinstance(result, dict) or result.get("pending", False):
                continue

            elapsed = result.get("execution_time")
            if (
                isinstance(elapsed, (int, float))
                and not isinstance(elapsed, bool)
                and math.isfinite(elapsed)
                and elapsed >= 0
            ):
                entries.append((result.get("display_name", key), float(elapsed)))
        return entries

    def _build_ui(self):
        header = tk.Frame(self, bg=self.BG)
        header.pack(fill="x", padx=30, pady=(22, 15))

        tk.Label(
            header, text="EXECUTION TIME COMPARISON",
            font=("Arial", 20, "bold"), fg=self.WHITE, bg=self.BG
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Execution time of the algorithms recorded in the comparison table",
            font=("Arial", 10), fg=self.GRAY, bg=self.BG
        ).pack(anchor="w", pady=(5, 0))

        panel = tk.Frame(
            self, bg=self.PANEL, highlightbackground="#333333", highlightthickness=1
        )
        panel.pack(fill="both", expand=True, padx=30, pady=(0, 12))

        self.chart = tk.Canvas(panel, bg="#151515", highlightthickness=0)
        self.chart.pack(fill="both", expand=True, padx=14, pady=14)
        self.chart.bind("<Configure>", self._on_resize)
        self.after_idle(self._draw_chart)

        footer = tk.Frame(self, bg=self.BG)
        footer.pack(fill="x", padx=30, pady=(0, 18))
        tk.Button(
            footer, text="← Back to Comparison", command=self._go_back,
            bg="#333333", fg=self.WHITE, activebackground="#444444",
            activeforeground=self.WHITE, relief="flat", cursor="hand2",
            font=("Arial", 9, "bold"), padx=14, pady=8
        ).pack(side="right")

    def _on_resize(self, _event=None):
        if self._resize_job is not None:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(120, self._draw_chart)

    def _draw_chart(self):
        self._resize_job = None
        if not self.winfo_exists() or self.chart is None or not self.chart.winfo_exists():
            return

        canvas = self.chart
        canvas.delete("all")
        width = max(canvas.winfo_width(), 600)
        height = max(canvas.winfo_height(), 340)
        left, right, top, bottom = 90, width - 35, 65, height - 85

        canvas.create_text(
            left, 25, anchor="w", text="Execution Time by Algorithm",
            fill=self.WHITE, font=("Arial", 13, "bold")
        )

        entries = self._get_executed_algorithms()
        if not entries:
            canvas.create_text(
                width / 2, height / 2,
                text="No executed algorithms with recorded execution times are available.",
                fill=self.GRAY, font=("Arial", 11), width=width - 80
            )
            return

        max_time = max(value for _, value in entries)
        axis_max = max_time * 1.15 if max_time > 0 else 1.0
        plot_height = bottom - top
        plot_width = right - left

        # Y-axis and horizontal grid lines
        canvas.create_line(left, top, left, bottom, fill="#888888")
        canvas.create_line(left, bottom, right, bottom, fill="#888888")
        for tick in range(5):
            ratio = tick / 4
            y = bottom - ratio * plot_height
            value = ratio * axis_max
            canvas.create_line(left, y, right, y, fill=self.GRID, dash=(2, 4))
            canvas.create_text(
                left - 10, y, text=f"{value:.4f}", fill=self.GRAY,
                anchor="e", font=("Arial", 8)
            )

        slot_width = plot_width / len(entries)
        bar_width = min(75, slot_width * 0.58)
        for index, (name, elapsed) in enumerate(entries):
            center_x = left + slot_width * (index + 0.5)
            bar_height = (elapsed / axis_max) * plot_height
            x1, x2 = center_x - bar_width / 2, center_x + bar_width / 2
            y1 = bottom - bar_height
            canvas.create_rectangle(
                x1, y1, x2, bottom, fill=self.RED, outline=self.RED
            )
            label_y = max(top - 2, y1 - 10)
            canvas.create_text(
                center_x, label_y, text=f"{elapsed:.6f} s",
                fill=self.WHITE, font=("Arial", 8, "bold"), anchor="s"
            )
            canvas.create_text(
                center_x, bottom + 17, text=name, fill=self.GRAY,
                font=("Arial", 8), width=max(slot_width - 5, 65)
            )

        canvas.create_text(
            20, (top + bottom) / 2, text="Execution Time (seconds)",
            fill=self.GRAY, angle=90, font=("Arial", 9)
        )
        canvas.create_text(
            (left + right) / 2, height - 18, text="Algorithm",
            fill=self.GRAY, font=("Arial", 9)
        )

    def _go_back(self):
        if callable(self.on_back):
            self.on_back()
