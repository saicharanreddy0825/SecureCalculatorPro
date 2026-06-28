import logging
import os
import sys
from collections import Counter
from datetime import datetime


class CalculatorError(Exception):
    """Base class for custom calculator errors."""


class InvalidInputError(CalculatorError):
    """Raised when the user enters invalid input."""


class DivisionByZeroError(CalculatorError):
    """Raised when division by zero is attempted."""


class Calculator:
    def calculate(self, first_number, second_number, operator):
        if operator == "+":
            return first_number + second_number
        if operator == "-":
            return first_number - second_number
        if operator == "*":
            return first_number * second_number
        if operator == "/":
            if second_number == 0:
                raise DivisionByZeroError("Cannot divide by zero.")
            return first_number / second_number
        raise InvalidInputError("Operator must be one of +, -, *, /.")


class HistoryManager:
    def __init__(self, file_path):
        self.file_path = file_path
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        with open(self.file_path, "a", encoding="utf-8"):
            pass

    def save_calculation(self, expression, result):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.file_path, "a", encoding="utf-8") as handle:
            handle.write(f"{timestamp} | {expression} = {result}\n")

    def read_history(self):
        if not os.path.exists(self.file_path) or os.path.getsize(self.file_path) == 0:
            return "No calculations recorded yet."
        with open(self.file_path, "r", encoding="utf-8") as handle:
            return handle.read().rstrip()


class LoggerManager:
    def __init__(self, file_path):
        self.file_path = file_path
        self.logger = logging.getLogger("calculator_app")
        self.logger.setLevel(logging.ERROR)
        self.logger.propagate = False
        self._ensure_logger()
        self._ensure_file_exists()

    def _ensure_logger(self):
        if not self.logger.handlers:
            handler = logging.FileHandler(self.file_path, encoding="utf-8")
            formatter = logging.Formatter(
                "%(asctime)s - %(levelname)s - %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

    def _ensure_file_exists(self):
        with open(self.file_path, "a", encoding="utf-8"):
            pass

    def log_error(self, error_type, message):
        self.logger.error("%s: %s", error_type, message)

    def read_errors(self):
        if not os.path.exists(self.file_path) or os.path.getsize(self.file_path) == 0:
            return "No errors logged yet."
        with open(self.file_path, "r", encoding="utf-8") as handle:
            return handle.read().rstrip()


class AnalyticsManager:
    def __init__(self, history_file_path, error_file_path):
        self.history_file_path = history_file_path
        self.error_file_path = error_file_path

    def generate_report(self):
        total_calculations = self._count_lines(self.history_file_path)
        error_types = []
        if os.path.exists(self.error_file_path):
            with open(self.error_file_path, "r", encoding="utf-8") as handle:
                for line in handle:
                    if " - ERROR - " in line:
                        error_text = line.split(" - ERROR - ", 1)[1].strip()
                        error_type = error_text.split(":", 1)[0]
                        error_types.append(error_type)

        error_count = len(error_types)
        counter = Counter(error_types)
        most_common = counter.most_common(1)[0][0] if counter else "None"

        return (
            f"Total Calculations: {total_calculations}\n"
            f"Total Errors: {error_count}\n"
            f"Most Common Error Type: {most_common}"
        )

    def _count_lines(self, file_path):
        if not os.path.exists(file_path):
            return 0
        with open(file_path, "r", encoding="utf-8") as handle:
            return sum(1 for _ in handle if _.strip())


class CalculatorApp:
    def __init__(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.history_path = os.path.join(base_dir, "history.txt")
        self.log_path = os.path.join(base_dir, "calculator.log")
        self.calculator = Calculator()
        self.history_manager = HistoryManager(self.history_path)
        self.logger_manager = LoggerManager(self.log_path)
        self.analytics_manager = AnalyticsManager(self.history_path, self.log_path)

    def run(self):
        while True:
            print("\n===== Calculator Menu =====")
            print("1. Perform Calculation")
            print("2. View Calculation History")
            print("3. View Error Report")
            print("4. Generate Analytics Report")
            print("5. Exit")

            try:
                choice = input("Enter your choice (1-5): ").strip()
                if choice == "1":
                    self._perform_calculation()
                elif choice == "2":
                    self._view_history()
                elif choice == "3":
                    self._view_error_report()
                elif choice == "4":
                    self._generate_analytics_report()
                elif choice == "5":
                    print("\nExiting calculator. Goodbye!")
                    sys.exit(0)
                else:
                    raise InvalidInputError(
                        "Invalid menu choice. Please select a number between 1 and 5."
                    )
            except CalculatorError as exc:
                self.logger_manager.log_error(exc.__class__.__name__, str(exc))
                print(f"Error: {exc}")
            except ValueError as exc:
                self.logger_manager.log_error("ValueError", str(exc))
                print(f"Error: {exc}")
            except Exception as exc:
                self.logger_manager.log_error("UnexpectedError", str(exc))
                print(f"Unexpected error: {exc}")
            else:
                print("Operation completed successfully.")
            finally:
                print("Returning to the main menu...")

    def _perform_calculation(self):
        try:
            first_number = self._get_number_input("Enter the first number: ")
            operator = self._get_operator_input("Enter the operator (+, -, *, /): ")
            second_number = self._get_number_input("Enter the second number: ")
            result = self.calculator.calculate(first_number, second_number, operator)
            expression = f"{first_number} {operator} {second_number}"
            print(f"\nResult: {expression} = {result}")
        except CalculatorError as exc:
            self.logger_manager.log_error(exc.__class__.__name__, str(exc))
            print(f"Error: {exc}")
        else:
            self.history_manager.save_calculation(expression, result)
            print("Calculation saved to history.")
        finally:
            print("Returning to the main menu...")

    def _view_history(self):
        print("\n===== Calculation History =====")
        print(self.history_manager.read_history())

    def _view_error_report(self):
        print("\n===== Error Report =====")
        print(self.logger_manager.read_errors())

    def _generate_analytics_report(self):
        print("\n===== Analytics Report =====")
        print(self.analytics_manager.generate_report())

    def _get_number_input(self, prompt):
        value = input(prompt).strip()
        if not value:
            raise InvalidInputError("Input cannot be empty.")
        try:
            return float(value)
        except ValueError as exc:
            raise InvalidInputError("Input must be a valid numeric value.") from exc

    def _get_operator_input(self, prompt):
        operator = input(prompt).strip()
        if not operator:
            raise InvalidInputError("Operator cannot be empty.")
        if operator not in {"+", "-", "*", "/"}:
            raise InvalidInputError("Operator must be one of +, -, *, /.")
        return operator


if __name__ == "__main__":
    CalculatorApp().run()
