import math

BG = "#151515"
GRID = "#343434"
TEXT = "#D0D0D0"
LINE = "#E82445"
POINT = "#FFFFFF"


def draw_line_chart(canvas, values, title, y_label="Fitness"):
    """Draw a simple line chart for a sequence of numeric values."""
    canvas.delete("all")
    width = max(canvas.winfo_width(), 520)
    height = max(canvas.winfo_height(), 260)
    left, right, top, bottom = 64, width - 24, 38, height - 48

    canvas.create_text(left, 15, anchor="w", text=title,
                       fill="white", font=("Arial", 11, "bold"))

    if not values:
        canvas.create_text(width / 2, height / 2,
                           text="No generation history is available for this run.",
                           fill=TEXT, font=("Arial", 10))
        return

    numeric = []
    for value in values:
        try:
            number = float(value)
        except (TypeError, ValueError):
            continue
        if math.isfinite(number):
            numeric.append(number)

    if not numeric:
        canvas.create_text(width / 2, height / 2,
                           text="Generation history contains no valid numeric values.",
                           fill=TEXT, font=("Arial", 10))
        return

    low, high = min(numeric), max(numeric)
    if high == low:
        padding = max(abs(high) * 0.05, 0.05)
        low -= padding
        high += padding

    canvas.create_line(left, top, left, bottom, fill="#888888", width=1)
    canvas.create_line(left, bottom, right, bottom, fill="#888888", width=1)

    for tick in range(5):
        ratio = tick / 4
        y = bottom - ratio * (bottom - top)
        value = low + ratio * (high - low)
        canvas.create_line(left, y, right, y, fill=GRID, dash=(2, 4))
        canvas.create_text(left - 9, y, text=f"{value:.3f}",
                           fill=TEXT, anchor="e", font=("Arial", 8))

    count = len(numeric)
    points = []
    for index, value in enumerate(numeric):
        x_ratio = index / max(count - 1, 1)
        y_ratio = (value - low) / (high - low)
        x = left + x_ratio * (right - left)
        y = bottom - y_ratio * (bottom - top)
        points.append((x, y))

    if len(points) == 1:
        x, y = points[0]
        canvas.create_oval(x - 4, y - 4, x + 4, y + 4,
                           fill=LINE, outline=POINT)
    else:
        for first, second in zip(points, points[1:]):
            canvas.create_line(*first, *second, fill=LINE, width=2,
                               smooth=False)
        for x, y in points:
            canvas.create_oval(x - 2.5, y - 2.5, x + 2.5, y + 2.5,
                               fill=LINE, outline=LINE)

    canvas.create_text((left + right) / 2, height - 12,
                       text="Generation", fill=TEXT,
                       font=("Arial", 9))
    canvas.create_text(14, (top + bottom) / 2, text=y_label,
                       fill=TEXT, angle=90, font=("Arial", 9))
    canvas.create_text(left, bottom + 17, text="1", fill=TEXT,
                       font=("Arial", 8))
    canvas.create_text(right, bottom + 17, text=str(count), fill=TEXT,
                       font=("Arial", 8))


def draw_experiment_chart(parent, results, parameter, metric="avg_time"):
    """Draw experiment results for different parameter configurations."""
    import tkinter as tk

    # Remove the previous chart if one exists
    for child in parent.winfo_children():
        child.destroy()

    canvas = tk.Canvas(
        parent,
        bg="#151515",
        highlightthickness=0
    )
    canvas.pack(fill="both", expand=True)

    metric_labels = {
        "avg_time": "Average Execution Time (s)",
        "best_colors": "Best Colors",
        "avg_colors": "Average Colors",
        "avg_generations": "Average Generations",
    }

    def draw(_event=None):
        canvas.delete("all")

        width = max(canvas.winfo_width(), 520)
        height = max(canvas.winfo_height(), 220)

        left, right = 70, width - 30
        top, bottom = 40, height - 55

        canvas.create_text(
            left, 15,
            anchor="w",
            text=f"{parameter} - {metric_labels.get(metric, metric)}",
            fill="white",
            font=("Arial", 11, "bold")
        )

        # Extract valid numeric values
        data = []

        for item in results:
            value = item.get(metric)
            if value is None:
                continue

            try:
                value = float(value)
            except (TypeError, ValueError):
                continue

            data.append((str(item.get("value", "")), value))

        if not data:
            canvas.create_text(
                width / 2,
                height / 2,
                text="No valid experiment results to display.",
                fill=TEXT,
                font=("Arial", 10)
            )
            return

        values = [item[1] for item in data]
        low, high = min(values), max(values)

        if low == high:
            padding = max(abs(high) * 0.05, 0.05)
            low -= padding
            high += padding

        # Draw axes and grid
        canvas.create_line(
            left, top, left, bottom,
            fill="#888888"
        )
        canvas.create_line(
            left, bottom, right, bottom,
            fill="#888888"
        )

        for tick in range(5):
            ratio = tick / 4
            y = bottom - ratio * (bottom - top)
            value = low + ratio * (high - low)

            canvas.create_line(
                left, y, right, y,
                fill=GRID,
                dash=(2, 4)
            )

            canvas.create_text(
                left - 8, y,
                text=f"{value:.2f}",
                fill=TEXT,
                anchor="e",
                font=("Arial", 8)
            )

        # Plot data points
        points = []

        for index, (label, value) in enumerate(data):
            x_ratio = index / max(len(data) - 1, 1)
            y_ratio = (value - low) / (high - low)

            x = left + x_ratio * (right - left)
            y = bottom - y_ratio * (bottom - top)

            points.append((x, y, label, value))

        for first, second in zip(points, points[1:]):
            canvas.create_line(
                first[0], first[1],
                second[0], second[1],
                fill=LINE,
                width=2
            )

        for x, y, label, value in points:
            canvas.create_oval(
                x - 4, y - 4,
                x + 4, y + 4,
                fill=LINE,
                outline=POINT
            )

            canvas.create_text(
                x, y - 12,
                text=f"{value:.2f}",
                fill=TEXT,
                font=("Arial", 8)
            )

            canvas.create_text(
                x, bottom + 15,
                text=label,
                fill=TEXT,
                font=("Arial", 8)
            )

        canvas.create_text(
            (left + right) / 2,
            height - 12,
            text=parameter,
            fill=TEXT,
            font=("Arial", 9)
        )

    canvas.bind("<Configure>", draw)
    canvas.after_idle(draw)

    return canvas
