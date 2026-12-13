import tkinter as tk
from tkinter import messagebox


from GUI.dashboard import Dashboard
from GUI.graph_input import GraphInput
from GUI.choose_algorithm import ChooseAlgorithm
from GUI.parameter_tuning import ParameterTuning
from GUI.results import Results
from GUI.comparison import ComparisonPage
from GUI.experiments_page import ExperimentsPage
from GUI.Performance.ga_performance import GAPerformancePage
from GUI.Performance.ma_performance import MAPerformancePage
from GUI.Performance.execution_time_comparison import ExecutionTimeComparisonPage


# ==========================================
# MAIN APPLICATION
# ==========================================

class GraphColoringApp(tk.Tk):

    ALGORITHMS = (
        "Backtracking Search",
        "Genetic Algorithm",
        "Memetic Algorithm"
    )

    def __init__(self):
        super().__init__()

        self.title("Graph Coloring Problem Solver")
        self.geometry("1200x760")
        self.resizable(True, True)
        self.configure(bg="#111111")

        # Current navigation state
        self.current_page = None

        self.dashboard_page = None
        self.graph_input_page = None
        self.algorithm_page = None
        self.parameter_page = None
        self.results_page = None
        self.comparison_page = None
        self.experiments_page = None
        self.performance_page = None
        self.execution_time_comparison_page = None

        # Application data
        self.graph_data = None
        self.selected_algorithm = None
        self.algorithm_result = None
        self.algorithm_params = {}

        self.comparison = {}

        # Registered algorithm implementations
        self.algorithm_runners = {}

        self.center_window()
        self.show_dashboard()

    # ==========================================
    # WINDOW MANAGEMENT
    # ==========================================

    def center_window(self):
        self.update_idletasks()

        width = 1200
        height = 760

        x = (self.winfo_screenwidth() - width) // 2
        y = (self.winfo_screenheight() - height) // 2

        self.geometry(f"{width}x{height}+{x}+{y}")

    # ==========================================
    # EXPERIMENT SIGNATURE
    # ==========================================

    @staticmethod
    def freeze_value(value):
        """
        Convert dictionaries, lists and sets into stable,
        comparable values for experiment identification.
        """

        if isinstance(value, dict):
            items = [
                (
                    GraphColoringApp.freeze_value(key),
                    GraphColoringApp.freeze_value(item)
                )
                for key, item in value.items()
            ]

            return tuple(sorted(items, key=repr))

        if isinstance(value, (list, tuple)):
            return tuple(
                GraphColoringApp.freeze_value(item)
                for item in value
            )

        if isinstance(value, set):
            items = [
                GraphColoringApp.freeze_value(item)
                for item in value
            ]

            return tuple(sorted(items, key=repr))

        return value

    @classmethod
    def create_graph_signature(cls, graph_data):
        """
        Create a graph signature independent of edge input order.
        """

        vertices = graph_data.get("vertices", 0)
        edges = graph_data.get("edges", []) or []

        normalized_edges = []

        for edge in edges:
            if len(edge) != 2:
                continue

            u, v = edge

            normalized_edge = tuple(
                sorted(
                    (
                        cls.freeze_value(u),
                        cls.freeze_value(v)
                    ),
                    key=repr
                )
            )

            normalized_edges.append(normalized_edge)

        normalized_edges.sort(key=repr)

        return (
            vertices,
            tuple(normalized_edges)
        )

    @classmethod
    def create_experiment_signature(
        cls,
        algorithm,
        graph_data,
        params
    ):
        """
        An experiment is identified by:
        1. Algorithm name
        2. Graph structure
        3. All user-selected parameters
        """

        graph_signature = cls.create_graph_signature(
            graph_data
        )

        params_signature = cls.freeze_value(
            params or {}
        )

        return (
            algorithm,
            graph_signature,
            params_signature
        )

    # ==========================================
    # PAGE MANAGEMENT
    # ==========================================

    def hide_current_page(self):
        if self.current_page is not None:
            self.current_page.pack_forget()

    def show_page(self, page):
        if page is None:
            return

        self.hide_current_page()

        self.current_page = page
        self.current_page.pack(fill="both", expand=True)

    def destroy_page(self, attribute):
        page = getattr(self, attribute, None)

        if page is not None:
            if page == self.current_page:
                self.current_page = None

            page.destroy()
            setattr(self, attribute, None)

    # ==========================================
    # DASHBOARD
    # ==========================================

    def show_dashboard(self):
        if self.dashboard_page is None:
            self.dashboard_page = Dashboard(
                self,
                on_continue=self.show_graph_input
            )

        self.show_page(self.dashboard_page)

    # ==========================================
    # GRAPH INPUT
    # ==========================================

    def show_graph_input(self):
        if self.graph_input_page is None:
            self.graph_input_page = GraphInput(
                self,
                on_back=self.show_dashboard,
                on_next=self.show_algorithm_selection
            )

        self.show_page(self.graph_input_page)

    def return_to_graph_input(self):
        self.destroy_page("parameter_page")
        self.destroy_page("results_page")
        self.destroy_page("comparison_page")

        if self.graph_input_page is not None:
            self.show_page(self.graph_input_page)
        else:
            self.show_graph_input()

    # ==========================================
    # ALGORITHM SELECTION
    # ==========================================

    def show_algorithm_selection(
        self,
        graph_data,
        reset_comparison=True
    ):
        self.graph_data = graph_data

        self.destroy_page("parameter_page")
        self.destroy_page("results_page")
        self.destroy_page("comparison_page")
        self.destroy_page("algorithm_page")

        if reset_comparison:
            self.comparison = {}

        self.algorithm_page = ChooseAlgorithm(
            self,
            graph_data=self.graph_data,
            on_back=self.return_to_graph_input,
            on_solve=self.run_selected_algorithm
        )

        self.show_page(self.algorithm_page)

    def return_to_algorithm_selection(self):
        self.destroy_page("parameter_page")

        if self.algorithm_page is not None:
            self.show_page(self.algorithm_page)
        else:
            self.show_algorithm_selection(
                self.graph_data,
                reset_comparison=False
            )

    # ==========================================
    # ALGORITHM REGISTRATION
    # ==========================================

    def register_algorithm(self, algorithm, runner):
        """
        Register an algorithm implementation.

        Expected runner signature:
            runner(graph_data, **params)

        Expected result format:
            {
                "success": bool,
                "colors": {vertex: color_index},
                "chromatic_number": int,
                "execution_time": float,
                "statistics": dict
            }
        """

        if algorithm not in self.ALGORITHMS:
            raise ValueError(f"Unknown algorithm: {algorithm}")

        if not callable(runner):
            raise TypeError("Algorithm runner must be callable.")

        self.algorithm_runners[algorithm] = runner

    # ==========================================
    # ALGORITHM ROUTING
    # ==========================================

    def run_selected_algorithm(
        self,
        algorithm,
        graph_data,
        ordering="original"
    ):
        self.selected_algorithm = algorithm
        self.graph_data = graph_data

        self.algorithm_result = None

        if algorithm not in self.ALGORITHMS:
            messagebox.showerror(
                "Invalid Algorithm",
                f"Unknown algorithm: {algorithm}",
                parent=self
            )
            return

        if algorithm in (
            "Genetic Algorithm",
            "Memetic Algorithm"
        ):
            self.show_parameter_tuning()

        else:
            params = {}

            if algorithm == "Backtracking Search":
                params["ordering"] = ordering

            self.execute_algorithm(
                algorithm,
                graph_data,
                params=params
            )

    # ==========================================
    # PARAMETER TUNING
    # ==========================================

    def show_parameter_tuning(self):
        self.destroy_page("parameter_page")
        self.destroy_page("results_page")
        self.destroy_page("comparison_page")

        self.parameter_page = ParameterTuning(
            self,
            algorithm=self.selected_algorithm,
            graph_data=self.graph_data,
            on_back=self.return_to_algorithm_selection,
            on_run=self.execute_algorithm
        )

        self.show_page(self.parameter_page)

    # ==========================================
    # PENDING RESULT
    # ==========================================

    def create_pending_result(self, algorithm, params=None):
        """
        Placeholder result used while an algorithm is not connected yet.
        """

        statistics = {
            "status": "Algorithm not connected yet"
        }

        if params:
            statistics.update(params)

        return {
            "success": False,
            "pending": True,
            "colors": {},
            "chromatic_number": None,
            "execution_time": 0.0,
            "statistics": statistics
        }

    # ==========================================
    # RESULT VALIDATION
    # ==========================================

    def validate_algorithm_result(self, result, graph_data):
        if not isinstance(result, dict):
            raise TypeError(
                "Algorithm must return a dictionary."
            )

        required_fields = (
            "success",
            "colors",
            "chromatic_number",
            "execution_time",
            "statistics"
        )

        missing = [
            field for field in required_fields
            if field not in result
        ]

        if missing:
            raise ValueError(
                f"Missing result fields: {', '.join(missing)}"
            )

        if not isinstance(result["success"], bool):
            raise TypeError("Result success must be a boolean.")

        if not isinstance(result["colors"], dict):
            raise TypeError("Result colors must be a dictionary.")

        if not isinstance(result["statistics"], dict):
            raise TypeError("Result statistics must be a dictionary.")

        elapsed = result["execution_time"]

        if (
            not isinstance(elapsed, (int, float))
            or isinstance(elapsed, bool)
            or elapsed < 0
        ):
            raise ValueError("Invalid execution time.")

        if result["success"]:
            number = result["chromatic_number"]

            if (
                not isinstance(number, int)
                or isinstance(number, bool)
                or number < 1
            ):
                raise ValueError("Invalid chromatic number.")

            colors = result["colors"]
            vertices = set(range(graph_data["vertices"]))

            normalized_colors = {}

            for vertex in vertices:
                color = colors.get(
                    vertex,
                    colors.get(str(vertex))
                )

                if (
                    not isinstance(color, int)
                    or isinstance(color, bool)
                    or color < 0
                ):
                    raise ValueError(
                        f"Missing or invalid color for vertex {vertex}."
                    )

                normalized_colors[vertex] = color

            for u, v in graph_data["edges"]:
                if normalized_colors[u] == normalized_colors[v]:
                    raise ValueError(
                        f"Invalid coloring: vertices {u} and {v} "
                        "have the same color."
                    )

            actual_number = len(set(normalized_colors.values()))

            if actual_number != number:
                raise ValueError(
                    "Chromatic number does not match the number "
                    "of colors used."
                )

            result["colors"] = normalized_colors

        return result

    # ==========================================
    # FIND EXISTING EXPERIMENT
    # ==========================================

    def find_existing_experiment(self, signature):
        """
        Return an already saved experiment with identical
        algorithm, graph and parameters.
        """

        for run_key, result in self.comparison.items():

            if not isinstance(result, dict):
                continue

            if result.get("_experiment_signature") == signature:
                return run_key, result

        return None, None

    # ==========================================
    # ALGORITHM EXECUTION
    # ==========================================

    def execute_algorithm(
        self,
        algorithm,
        graph_data,
        params=None
    ):
        self.selected_algorithm = algorithm
        self.graph_data = graph_data
        self.algorithm_params = dict(params or {})

        if algorithm not in self.ALGORITHMS:
            messagebox.showerror(
                "Invalid Algorithm",
                f"Unknown algorithm: {algorithm}",
                parent=self
            )
            return

        # Create a unique identity for this experiment
        experiment_signature = self.create_experiment_signature(
            algorithm,
            graph_data,
            self.algorithm_params
        )

        # Check for an identical experiment BEFORE running it
        existing_key, existing_result = self.find_existing_experiment(
            experiment_signature
        )

        if existing_result is not None:

            self.algorithm_result = existing_result

            messagebox.showinfo(
                "Experiment Already Exists",
                "This experiment has already been recorded.\n\n"
                f"{existing_result.get('display_name', existing_key)}\n\n"
                "The previous result will be displayed without "
                "adding a duplicate.",
                parent=self
            )

            self.show_results(existing_result)
            return

        self.configure(cursor="watch")
        self.update_idletasks()

        try:
            runner = self.algorithm_runners.get(algorithm)

            if runner is not None:
                result = runner(
                    graph_data,
                    **self.algorithm_params
                )

            else:
                result = self.create_pending_result(
                    algorithm,
                    self.algorithm_params
                )

            result = self.validate_algorithm_result(
                result,
                graph_data
            )

            self.algorithm_result = result

            # Count previous experiments for this algorithm
            previous_runs = [
                item for item in self.comparison.values()
                if isinstance(item, dict)
                and item.get("_algorithm") == algorithm
            ]

            run_number = len(previous_runs) + 1

            display_name = f"{algorithm} #{run_number}"

            if algorithm == "Backtracking Search":
                ordering = self.algorithm_params.get(
                    "ordering",
                    "original"
                )

                display_name = (
                    f"{algorithm} ({str(ordering).title()}) "
                    f"#{run_number}"
                )

            # Store experiment information
            result["_algorithm"] = algorithm
            result["_run_number"] = run_number
            result["_experiment_signature"] = experiment_signature
            result["_experiment_params"] = dict(
                self.algorithm_params
            )
            result["_graph_signature"] = (
                self.create_graph_signature(graph_data)
            )
            result["display_name"] = display_name

            # Save experiment without overwriting previous runs
            run_key = f"{algorithm} #{run_number}"

            self.comparison[run_key] = result

            self.show_results(result)

        except Exception as error:
            messagebox.showerror(
                "Algorithm Error",
                f"An error occurred:\n\n{error}",
                parent=self
            )

        finally:
            self.configure(cursor="")

    # ==========================================
    # RESULTS
    # ==========================================

    def show_results(self, result=None):
        self.destroy_page("results_page")

        self.results_page = Results(
            self,
            graph_data=self.graph_data,
            algorithm=self.selected_algorithm,
            result=result,
            comparison=self.comparison,
            on_back=self.return_to_previous_settings,
            on_new_graph=self.start_new_graph,
            on_comparison=self.show_comparison
        )

        self.show_page(self.results_page)

    def return_to_previous_settings(self):
        self.destroy_page("results_page")

        if self.selected_algorithm in (
            "Genetic Algorithm",
            "Memetic Algorithm"
        ):
            self.show_parameter_tuning()

        elif self.algorithm_page is not None:
            self.show_page(self.algorithm_page)

        else:
            self.show_algorithm_selection(
                self.graph_data,
                reset_comparison=False
            )

    # ==========================================
    # COMPARISON
    # ==========================================

    def show_comparison(self):
        self.destroy_page("experiments_page")
        self.destroy_page("performance_page")
        self.destroy_page("comparison_page")

        self.comparison_page = ComparisonPage(
            self,
            comparison=self.comparison,
            graph_data=self.graph_data,
            on_back=self.return_to_results,
            on_run_another=self.return_to_algorithm_selection,
            on_new_graph=self.start_new_graph,
            on_experiments=self.show_experiments,
            on_performance=self.show_performance,
            on_execution_time_comparison=self.show_execution_time_comparison
        )

        self.show_page(self.comparison_page)

    def return_to_results(self):
        if self.results_page is not None:
            self.show_page(self.results_page)
        else:
            self.show_results(self.algorithm_result)


    # ==========================================
    # SINGLE-RUN PERFORMANCE PAGES
    # ==========================================

    def show_performance(self, algorithm, result):
        self.destroy_page("performance_page")

        if algorithm == "Genetic Algorithm":
            page_class = GAPerformancePage
        elif algorithm == "Memetic Algorithm":
            page_class = MAPerformancePage
        else:
            messagebox.showinfo(
                "Performance Plot",
                "Generation-based plots are available for GA and MA.",
                parent=self
            )
            return

        self.performance_page = page_class(
            self,
            result=result,
            graph_data=self.graph_data,
            on_back=self.return_to_comparison_from_performance
        )
        self.show_page(self.performance_page)

    def return_to_comparison_from_performance(self):
        self.destroy_page("performance_page")
        self.show_comparison()

    def show_execution_time_comparison(self):
        self.destroy_page("execution_time_comparison_page")
        self.execution_time_comparison_page = ExecutionTimeComparisonPage(
            self,
            comparison=self.comparison_page.comparison if self.comparison_page else {},
            on_back=self.return_to_comparison_from_execution_time
        )
        self.show_page(self.execution_time_comparison_page)

    def return_to_comparison_from_execution_time(self):
        self.destroy_page("execution_time_comparison_page")
        self.show_comparison()

    # ==========================================
    # PARAMETER EXPERIMENTS
    # ==========================================

    def show_experiments(self, algorithm="Genetic Algorithm"):
        """Open parameter experiments for GA or MA on the current graph."""
        if not self.graph_data:
            messagebox.showerror(
                "No Graph",
                "Please enter or select a graph before running experiments.",
                parent=self
            )
            return

        self.destroy_page("experiments_page")
        self.experiments_page = ExperimentsPage(
            self,
            graph_data=self.graph_data,
            on_back=self.show_comparison,
            algorithm=algorithm
        )
        self.show_page(self.experiments_page)

    # ==========================================
    # NEW GRAPH
    # ==========================================

    def start_new_graph(self):
        self.destroy_page("results_page")
        self.destroy_page("parameter_page")
        self.destroy_page("algorithm_page")
        self.destroy_page("comparison_page")
        self.destroy_page("experiments_page")
        self.destroy_page("performance_page")
        self.destroy_page("execution_time_comparison_page")

        self.graph_data = None
        self.selected_algorithm = None
        self.algorithm_result = None
        self.algorithm_params = {}
        self.comparison = {}

        if self.graph_input_page is not None:
            self.graph_input_page.clear_all()

        self.show_graph_input()
