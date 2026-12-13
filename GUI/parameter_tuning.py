import tkinter as tk
from tkinter import messagebox
import math


BG = "#111111"
CARD = "#1D1D1D"
CARD2 = "#252525"
RED = "#E82445"
LIGHT_RED = "#D63838"
WHITE = "#FFFFFF"
GRAY = "#D0D0D0"
MUTED = "#999999"
BORDER = "#363636"


class ParameterTuning(tk.Frame):
    """Parameter configuration page for GA and MA."""

    def __init__(
        self,
        parent,
        algorithm,
        graph_data,
        on_back=None,
        on_run=None
    ):
        super().__init__(parent, bg=BG)

        self.algorithm = algorithm
        self.graph_data = graph_data or {}
        self.on_back = on_back
        self.on_run = on_run

        # Default GA / MA parameters
        self.population_var = tk.StringVar(value="20")
        self.generations_var = tk.StringVar(value="100")
        self.mutation_var = tk.StringVar(value="0.05")
        self.crossover_var = tk.StringVar(value="0.8")
        self.retries_var = tk.StringVar(value="5")

        # Algorithm-specific choices (only options implemented by each runner).
        self.local_steps_var = tk.StringVar(value="35")
        self.ordering_var = tk.StringVar(value="original")
        self.selection_var = tk.StringVar(value="tournament")
        self.crossover_type_var = tk.StringVar(value="one_point")
        self.mutation_type_var = tk.StringVar(value="random_reset")
        self.survivor_var = tk.StringVar(value="elitism")

        self.build_ui()

    # ==========================================
    # UI
    # ==========================================

    def build_ui(self):

        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=22, pady=(12, 5))

        tk.Label(
            header,
            text="◈  AI PROJECT",
            font=("Arial", 12, "bold"),
            fg=LIGHT_RED,
            bg=BG
        ).pack(side="left")

        tk.Label(
            header,
            text="GRAPH COLORING SOLVER",
            font=("Arial", 8, "bold"),
            fg=MUTED,
            bg=BG
        ).pack(side="right")

        # Heading
        heading = tk.Frame(self, bg=BG)
        heading.pack(fill="x", padx=24, pady=(4, 10))

        tk.Label(
            heading,
            text="Parameter Tuning",
            font=("Arial", 20, "bold"),
            fg=WHITE,
            bg=BG
        ).pack(anchor="w")

        tk.Label(
            heading,
            text=f"Configure {self.algorithm} before running it",
            font=("Arial", 9),
            fg=GRAY,
            bg=BG
        ).pack(anchor="w", pady=(2, 0))

        # Graph Summary
        vertices = self.graph_data.get("vertices", 0)
        edges = len(self.graph_data.get("edges", []))

        summary = tk.Frame(
            self,
            bg=CARD,
            highlightthickness=1,
            highlightbackground=BORDER
        )

        summary.pack(fill="x", padx=22, pady=(0, 12))

        tk.Label(
            summary,
            text=f"CURRENT GRAPH     Vertices: {vertices}     |     Edges: {edges}",
            font=("Arial", 9, "bold"),
            fg=WHITE,
            bg=CARD
        ).pack(anchor="w", padx=14, pady=10)

        # Body
        body = tk.Frame(self, bg=BG)
        body.pack(
            fill="both",
            expand=True,
            padx=22,
            pady=(0, 8)
        )

        # Settings
        settings = tk.Frame(
            body,
            bg=CARD,
            highlightthickness=1,
            highlightbackground=BORDER
        )
        settings.pack(fill="x", pady=(0, 10))

        tk.Label(
            settings,
            text="ALGORITHM PARAMETERS",
            font=("Arial", 9, "bold"),
            fg=LIGHT_RED,
            bg=CARD
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=14, pady=(12, 8))

        row = 1
        if self.algorithm == "Backtracking Search":
            self._choice(
                settings, "Vertex Ordering", self.ordering_var, row,
                [("Original Ordering", "original"), ("Degree Ordering", "degree")],
                "Original keeps input order; Degree processes higher-degree vertices first."
            )
        else:
            self._field(settings, "Population Size", self.population_var, row,
                        "Number of candidate solutions. Default: 20")
            row += 1
            self._field(settings, "Max Generations", self.generations_var, row,
                        "Maximum evolutionary iterations. Default: 100")
            row += 1
            self._field(settings, "Mutation Rate (0 - 1)", self.mutation_var, row,
                        "Probability of mutation. Default: 0.05")
            row += 1
            self._field(settings, "Crossover Rate (0 - 1)", self.crossover_var, row,
                        "Probability of crossover. Default: 0.8")
            row += 1
            self._field(settings, "Retries", self.retries_var, row,
                        "Attempts for each color count k. Default: 5")
            row += 1

            if self.algorithm in ("Genetic Algorithm", "Memetic Algorithm"):
                self._choice(settings, "Parent Selection", self.selection_var, row,
                             [("Tournament Selection", "tournament"),
                              ("Roulette Wheel Selection", "roulette_wheel")],
                             "Choose one of the two supported parent-selection methods.")
                row += 1
                self._choice(settings, "Crossover Type", self.crossover_type_var, row,
                             [("One-Point", "one_point"), ("Two-Point", "two_point"),
                              ("Three-Point", "three_point")],
                             "Crossover operator used to create offspring.")
                row += 1

            self._choice(settings, "Mutation Type", self.mutation_type_var, row,
                         [("Random Reset", "random_reset"),
                          ("Conflict Directed", "conflict_directed")],
                         "Select how chromosome genes are mutated.")
            row += 1
            self._choice(settings, "Survivor Strategy", self.survivor_var, row,
                         [("Elitism", "elitism"), ("Generational", "generational")],
                         "Elitism preserves the best candidates; Generational replaces the population.")
            row += 1

            if self.algorithm == "Memetic Algorithm":
                self._field(settings, "Local Search Steps", self.local_steps_var, row,
                            "Local improvement attempts per individual. Use 0 to disable Local Search.")

        settings.grid_columnconfigure(1, weight=1)

        # Footer
        footer = tk.Frame(self, bg=BG)
        footer.pack(fill="x", padx=22, pady=(0, 10))

        self._button(
            footer,
            "← Back",
            self.go_back,
            bg=CARD2,
            active="#383838"
        ).pack(side="left", ipadx=12, ipady=6)

        self._button(
            footer,
            "Run Algorithm  →",
            self.run
        ).pack(side="right", ipadx=16, ipady=6)

    # ==========================================
    # INPUT FIELD
    # ==========================================

    def _field(self, parent, label, variable, row, help_text):

        tk.Label(
            parent,
            text=label,
            font=("Arial", 9, "bold"),
            fg=GRAY,
            bg=CARD
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=14,
            pady=7
        )

        entry = tk.Entry(
            parent,
            textvariable=variable,
            font=("Arial", 9),
            fg=WHITE,
            bg="#121212",
            insertbackground=WHITE,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=RED,
            width=18
        )

        entry.grid(
            row=row,
            column=1,
            sticky="w",
            padx=(8, 14),
            pady=7,
            ipady=5
        )

        tk.Label(
            parent,
            text=help_text,
            font=("Arial", 8),
            fg=MUTED,
            bg=CARD
        ).grid(
            row=row,
            column=2,
            sticky="w",
            padx=(0, 12),
            pady=7
        )

    def _choice(self, parent, label, variable, row, options, help_text):
        tk.Label(parent, text=label, font=("Arial", 9, "bold"),
                 fg=GRAY, bg=CARD).grid(row=row, column=0, sticky="w",
                                        padx=14, pady=6)
        menu = tk.OptionMenu(parent, variable, *[value for _label, value in options])
        menu.configure(bg="#121212", fg=WHITE, activebackground=CARD2,
                       activeforeground=WHITE, relief="flat", bd=0,
                       highlightthickness=1, highlightbackground=BORDER,
                       font=("Arial", 9), width=19)
        menu["menu"].configure(bg=CARD2, fg=WHITE, activebackground=RED,
                               activeforeground=WHITE)
        menu.grid(row=row, column=1, sticky="w", padx=(8, 14), pady=5, ipady=2)
        labels = {value: label for label, value in options}
        variable.trace_add("write", lambda *_args, m=menu, v=variable, d=labels:
                           m.configure(text=d.get(v.get(), v.get())))
        menu.configure(text=labels.get(variable.get(), variable.get()))
        tk.Label(parent, text=help_text, font=("Arial", 8), fg=MUTED,
                 bg=CARD, wraplength=470, justify="left").grid(
                     row=row, column=2, sticky="w", padx=(0, 12), pady=5)

    # ==========================================
    # BUTTON
    # ==========================================

    def _button(
        self,
        parent,
        text,
        command,
        bg=RED,
        active=LIGHT_RED
    ):

        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", 9, "bold"),
            fg=WHITE,
            bg=bg,
            activebackground=active,
            activeforeground=WHITE,
            relief="flat",
            bd=0,
            cursor="hand2"
        )

    # ==========================================
    # NAVIGATION
    # ==========================================

    def go_back(self):

        if callable(self.on_back):
            self.on_back()

    # ==========================================
    # VALIDATION
    # ==========================================

    def validate_parameters(self):

        try:
            if self.algorithm == "Backtracking Search":
                return {"ordering": self.ordering_var.get()}

            population = int(self.population_var.get().strip())
            generations = int(self.generations_var.get().strip())
            mutation = float(self.mutation_var.get().strip())
            crossover = float(self.crossover_var.get().strip())
            retries = int(self.retries_var.get().strip())

            if not 10 <= population <= 2000:
                raise ValueError(
                    "Population Size must be between 10 and 2000."
                )

            if not 1 <= generations <= 10000:
                raise ValueError(
                    "Max Generations must be between 1 and 10000."
                )

            if not math.isfinite(mutation):
                raise ValueError(
                    "Mutation Rate must be a finite number."
                )

            if not 0.0 <= mutation <= 1.0:
                raise ValueError(
                    "Mutation Rate must be between 0 and 1."
                )

            if not math.isfinite(crossover):
                raise ValueError(
                    "Crossover Rate must be a finite number."
                )

            if not 0.0 <= crossover <= 1.0:
                raise ValueError(
                    "Crossover Rate must be between 0 and 1."
                )

            if not 1 <= retries <= 100:
                raise ValueError(
                    "Retries must be between 1 and 100."
                )

            params = {
                "population_size": population,
                "max_generations": generations,
                "mutation_rate": mutation,
                "crossover_rate": crossover,
                "retries": retries,
                "mutation_type": self.mutation_type_var.get(),
                "survivor_strategy": self.survivor_var.get(),
                "elitism": self.survivor_var.get() == "elitism"
            }

            if self.algorithm in ("Genetic Algorithm", "Memetic Algorithm"):
                params["selection_method"] = self.selection_var.get()
                params["crossover_type"] = self.crossover_type_var.get()

            if self.algorithm == "Memetic Algorithm":
                local_steps = int(self.local_steps_var.get().strip())
                if not 0 <= local_steps <= 1000:
                    raise ValueError("Local Search Steps must be between 0 and 1000.")
                params["local_steps"] = local_steps

            return params

        except ValueError as error:
            raise ValueError(str(error))

    # ==========================================
    # RUN ALGORITHM
    # ==========================================

    def run(self):

        try:
            params = self.validate_parameters()

        except ValueError as error:

            messagebox.showerror(
                "Invalid Parameters",
                str(error),
                parent=self
            )

            return

        if callable(self.on_run):

            self.on_run(
                self.algorithm,
                self.graph_data,
                params
            )

        else:

            messagebox.showwarning(
                "Algorithm Not Connected",
                "No algorithm execution callback is connected.",
                parent=self
            )
