#David Britt
#CIS261
#WK10 VIBE Coding


"""Student Grade Calculator.

Uses a list of dictionaries to store student records and supports ESC to exit.
"""

import os
import sys

DATA_FILE = "student_grades.txt"
ESCAPE = object()


def get_key():
    """Read one keypress, including ESC, from a terminal."""
    if os.name == "nt":
        import msvcrt

        return msvcrt.getwch()

    try:
        import termios
        import tty
    except ImportError:
        return None

    try:
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            return sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    except (OSError, AttributeError, termios.error):
        return None


def read_line(prompt):
    """Read a line while allowing ESC to cancel the whole program."""
    if not sys.stdin.isatty():
        try:
            value = input(prompt)
        except (EOFError, KeyboardInterrupt):
            return ESCAPE
        return ESCAPE if value == "\x1b" else value

    sys.stdout.write(prompt)
    sys.stdout.flush()
    chars = []

    while True:
        key = get_key()
        if key is None:
            return ESCAPE
        if key == "\x1b":
            sys.stdout.write("\n")
            sys.stdout.flush()
            return ESCAPE
        if key in ("\r", "\n"):
            sys.stdout.write("\n")
            sys.stdout.flush()
            return "".join(chars)
        if key in ("\b", "\x7f"):
            if chars:
                chars.pop()
                sys.stdout.write("\b \b")
                sys.stdout.flush()
            continue
        if key == "\x03":
            raise KeyboardInterrupt
        if key.isprintable():
            chars.append(key)
            sys.stdout.write(key)
            sys.stdout.flush()


def calculate_average(test1, test2, test3):
    """Return the average of three test scores."""
    return (test1 + test2 + test3) / 3.0


def calculate_grade(average):
    """Return the letter grade for an average score."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def get_score(prompt):
    """Prompt until a valid score from 0 through 100 is entered."""
    while True:
        value = read_line(prompt)
        if value is ESCAPE:
            return ESCAPE
        try:
            score = float(value)
            if 0 <= score <= 100:
                return score
            print("Score must be between 0 and 100.")
        except ValueError:
            print("Please enter a valid number.")


def add_student(records):
    """Prompt for and append a new student record."""
    name = read_line("Student name: ")
    if name is ESCAPE:
        return False
    if not name.strip():
        print("Student name cannot be empty.")
        return True

    student_id = read_line("Student ID: ")
    if student_id is ESCAPE:
        return False
    if not student_id.strip():
        print("Student ID cannot be empty.")
        return True

    test1 = get_score("Test 1 score: ")
    if test1 is ESCAPE:
        return False
    test2 = get_score("Test 2 score: ")
    if test2 is ESCAPE:
        return False
    test3 = get_score("Test 3 score: ")
    if test3 is ESCAPE:
        return False

    average = calculate_average(test1, test2, test3)
    student = {
        "name": name.strip(),
        "id": student_id.strip(),
        "test1": test1,
        "test2": test2,
        "test3": test3,
        "average": average,
        "grade": calculate_grade(average),
    }
    records.append(student)
    print("Added student:")
    print("Name: {}".format(student["name"]))
    print("ID: {}".format(student["id"]))
    print("Average grade: {:.2f}".format(student["average"]))
    print("Letter grade: {}".format(student["grade"]))
    return True


def display_students(records):
    """Display all students in a formatted table."""
    if not records:
        print("No student records available.")
        return

    print("\n{:<20} {:<12} {:>8} {:>8} {:>8} {:>10} {:>6}".format(
        "Name", "ID", "Test 1", "Test 2", "Test 3", "Average", "Grade"
    ))
    print("-" * 78)
    for student in records:
        print("{:<20} {:<12} {:>8.2f} {:>8.2f} {:>8.2f} {:>10.2f} {:>6}".format(
            student["name"], student["id"], student["test1"],
            student["test2"], student["test3"], student["average"],
            student["grade"]
        ))
    print()


def display_statistics(records):
    """Calculate and display class statistics."""
    if not records:
        print("No student records available.")
        return

    averages = [student["average"] for student in records]
    print("\nClass Statistics")
    print("Highest average: {:.2f}".format(max(averages)))
    print("Lowest average:  {:.2f}".format(min(averages)))
    print("Class average:   {:.2f}".format(sum(averages) / len(averages)))
    print("\nGrade Distribution")
    for grade in "ABCDF":
        count = sum(student["grade"] == grade for student in records)
        print("{}: {}".format(grade, count))
    print()


def search_student(records):
    """Search for a student by name, ignoring case."""
    name = read_line("Enter student name to search: ")
    if name is ESCAPE:
        return False

    matches = [
        student for student in records
        if student["name"].casefold() == name.strip().casefold()
    ]
    if not matches:
        print("No student found with that name.")
    else:
        display_students(matches)
    return True


def save_records(records, filename=DATA_FILE):
    """Save records to a pipe-delimited text file."""
    try:
        with open(filename, "w", encoding="utf-8") as file:
            for student in records:
                file.write("{}|{}|{:.2f}|{:.2f}|{:.2f}|{:.2f}|{}\n".format(
                    student["name"], student["id"], student["test1"],
                    student["test2"], student["test3"], student["average"],
                    student["grade"]
                ))
        print("Records saved to {}.".format(filename))
        return True
    except OSError as error:
        print("Error saving records: {}".format(error))
        return False


def load_records(filename=DATA_FILE):
    """Load and validate records from a pipe-delimited text file."""
    records = []
    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print("Skipping malformed line {} in {}.".format(
                        line_number, filename
                    ))
                    continue
                name, student_id, test1, test2, test3, average, grade = fields
                try:
                    test1 = float(test1)
                    test2 = float(test2)
                    test3 = float(test3)
                    average = float(average)
                except ValueError:
                    print("Skipping invalid score on line {}.".format(line_number))
                    continue

                if not all(0 <= score <= 100 for score in (test1, test2, test3)):
                    print("Skipping invalid score on line {}.".format(line_number))
                    continue

                if not name or not student_id:
                    print("Skipping incomplete line {}.".format(line_number))
                    continue

                calculated_average = calculate_average(test1, test2, test3)
                records.append({
                    "name": name,
                    "id": student_id,
                    "test1": test1,
                    "test2": test2,
                    "test3": test3,
                    "average": calculated_average,
                    "grade": calculate_grade(calculated_average),
                })
        print("Loaded {} record(s) from {}.".format(len(records), filename))
    except FileNotFoundError:
        print("No saved record file found; starting with an empty list.")
    except OSError as error:
        print("Error loading records: {}".format(error))
    return records


def show_menu():
    """Print the main menu."""
    print("\nStudent Grade Calculator")
    print("1. Add new student")
    print("2. Display all students")
    print("3. Display class statistics")
    print("4. Search for a student")
    print("5. Save records")
    print("ESC. Exit")


def main():
    """Run the Student Grade Calculator."""
    records = load_records()

    while True:
        show_menu()
        sys.stdout.write("Choose an option (or press ESC): ")
        sys.stdout.flush()
        key = get_key()
        sys.stdout.write("\n")
        sys.stdout.flush()

        if key == "\x1b":
            print("Saving records before exit...")
            save_records(records)
            print("Goodbye!")
            return
        if key == "1":
            if not add_student(records):
                print("Saving records before exit...")
                save_records(records)
                print("Goodbye!")
                return
        elif key == "2":
            display_students(records)
        elif key == "3":
            display_statistics(records)
        elif key == "4":
            if not search_student(records):
                print("Saving records before exit...")
                save_records(records)
                print("Goodbye!")
                return
        elif key == "5":
            save_records(records)
        elif key is None:
            print("Unable to read a key. Entering non-interactive mode.")
            try:
                choice = input("Choose 1-5 or type ESC: ")
            except (EOFError, KeyboardInterrupt):
                return
            if choice == "\x1b" or choice.upper() == "ESC":
                save_records(records)
                print("Goodbye!")
                return
            # Reuse the menu logic for the fallback choice.
            if choice == "1":
                if not add_student(records):
                    save_records(records)
                    return
            elif choice == "2":
                display_students(records)
            elif choice == "3":
                display_statistics(records)
            elif choice == "4":
                if not search_student(records):
                    save_records(records)
                    return
            elif choice == "5":
                save_records(records)
            else:
                print("Invalid choice. Please select 1-5 or press ESC.")
        else:
            print("Invalid choice. Please select 1-5 or press ESC.")


if __name__ == "__main__":
    main()
