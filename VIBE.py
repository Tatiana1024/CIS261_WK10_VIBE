#Tatiana Garica
#CIS261
#WK10 VIBE Coding

import os
import sys


DATA_FILE = "student_grades.txt"


def get_letter_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


class Student:
    def __init__(self, name, student_id, test_scores):
        self.name = name
        self.student_id = student_id
        self.test_scores = test_scores
        self.average = sum(test_scores) / 3
        self.grade = get_letter_grade(self.average)


def get_required_text(prompt):
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be blank.")
        elif "|" in value:
            print("The | character cannot be used in this field.")
        else:
            return value


def get_test_score(test_number):
    while True:
        try:
            score = float(input(f"Enter Test {test_number} score (0-100): "))
        except ValueError:
            print("Please enter a numeric score.")
            continue

        if 0 <= score <= 100:
            return score
        print("Test scores must be between 0 and 100.")


def display_student_table(student_records):
    if not student_records:
        print("There are no student records to display.")
        return

    headers = ["Name", "ID", "Test 1", "Test 2", "Test 3", "Average", "Grade"]
    rows = []
    for student in student_records:
        rows.append(
            [
                student.name,
                student.student_id,
                f"{student.test_scores[0]:.2f}",
                f"{student.test_scores[1]:.2f}",
                f"{student.test_scores[2]:.2f}",
                f"{student.average:.2f}",
                student.grade,
            ]
        )

    widths = [
        max(len(headers[column]), *(len(row[column]) for row in rows))
        for column in range(len(headers))
    ]
    divider = "+-" + "-+-".join("-" * width for width in widths) + "-+"

    def format_row(values):
        return "| " + " | ".join(
            f"{value:<{widths[column]}}"
            for column, value in enumerate(values)
        ) + " |"

    print(divider)
    print(format_row(headers))
    print(divider)
    for row in rows:
        print(format_row(row))
    print(divider)


def display_class_statistics(student_records):
    if not student_records:
        print("Class statistics are unavailable because there are no records.")
        return

    highest = max(student_records, key=lambda student: student.average)
    lowest = min(student_records, key=lambda student: student.average)
    class_average = sum(student.average for student in student_records) / len(
        student_records
    )

    print(f"Highest average: {highest.average:.2f} ({highest.name}, ID {highest.student_id})")
    print(f"Lowest average: {lowest.average:.2f} ({lowest.name}, ID {lowest.student_id})")
    print(f"Class average: {class_average:.2f}")


def add_student_record(student_records):
    name = get_required_text("Enter student name: ")
    student_id = get_required_text("Enter student ID: ")
    test_scores = [get_test_score(number) for number in range(1, 4)]
    student = Student(name, student_id, test_scores)
    student_records.append(student)
    print(f"Record added for {student.name}. Average: {student.average:.2f}, grade: {student.grade}.")


def search_students(student_records):
    if not student_records:
        print("There are no student records to search.")
        return

    search_name = get_required_text("Enter a name to search for: ").casefold()
    matches = [
        student
        for student in student_records
        if search_name in student.name.casefold()
    ]
    if matches:
        display_student_table(matches)
    else:
        print(f"No student names matched '{search_name}'.")


def get_menu_choice():
    prompt = "Choose an option (press ESC to exit): "

    if os.name == "nt":
        import msvcrt

        print(prompt, end="", flush=True)
        choice = msvcrt.getwch()
        print()
        return choice

    if sys.stdin.isatty():
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        print(prompt, end="", flush=True)
        try:
            tty.setraw(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(
                file_descriptor, termios.TCSADRAIN, previous_settings
            )
        print()
        return choice

    return input(prompt).strip()


def save_student_records(student_records):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as data_file:
            for student in student_records:
                fields = [
                    student.name,
                    student.student_id,
                    *(f"{score:.2f}" for score in student.test_scores),
                    f"{student.average:.2f}",
                    student.grade,
                ]
                data_file.write("|".join(fields) + "\n")
    except OSError as error:
        print(f"Could not save student records to {DATA_FILE}: {error}")
        return False

    print(f"Saved {len(student_records)} student record(s) to {DATA_FILE}.")
    return True


def load_student_records():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as data_file:
            lines = data_file.readlines()
    except FileNotFoundError:
        print(f"No saved records found in {DATA_FILE}; starting with an empty list.")
        return [], True
    except OSError as error:
        print(f"Could not load student records from {DATA_FILE}: {error}")
        return [], False

    student_records = []
    file_is_valid = True
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue

        fields = line.rstrip("\r\n").split("|")
        if len(fields) != 7:
            print(f"Skipping invalid record on line {line_number}: expected 7 fields.")
            file_is_valid = False
            continue

        name, student_id = fields[0].strip(), fields[1].strip()
        try:
            test_scores = [float(fields[index]) for index in range(2, 5)]
            saved_average = float(fields[5])
        except ValueError:
            print(f"Skipping invalid numeric data on line {line_number}.")
            file_is_valid = False
            continue

        if (
            not name
            or not student_id
            or any("|" in value for value in (name, student_id))
            or any(not 0 <= score <= 100 for score in test_scores)
        ):
            print(f"Skipping invalid student data on line {line_number}.")
            file_is_valid = False
            continue

        student = Student(name, student_id, test_scores)
        saved_grade = fields[6].strip().upper()
        if (
            f"{saved_average:.2f}" != f"{student.average:.2f}"
            or saved_grade != student.grade
        ):
            print(
                f"Average or grade on line {line_number} did not match the test scores; "
                "recalculated it."
            )
        student_records.append(student)

    print(f"Loaded {len(student_records)} student record(s) from {DATA_FILE}.")
    return student_records, file_is_valid


def main():
    student_records, file_is_valid = load_student_records()

    while True:
        print("\nStudent Grade Calculator")
        print("1. Add a student record")
        print("2. Display all students")
        print("3. Display class statistics")
        print("4. Search by student name")
        print("5. Save student records")
        print("6. Exit")
        choice = get_menu_choice()

        if choice == "\x1b" or choice.casefold() == "esc" or choice == "6":
            if file_is_valid:
                save_student_records(student_records)
            else:
                print(
                    "Automatic saving was skipped because the data file had errors. "
                    "Use option 5 to overwrite it intentionally."
                )
            print("Goodbye.")
            break
        if choice == "1":
            add_student_record(student_records)
        elif choice == "2":
            display_student_table(student_records)
        elif choice == "3":
            display_class_statistics(student_records)
        elif choice == "4":
            search_students(student_records)
        elif choice == "5":
            file_is_valid = save_student_records(student_records)
        else:
            print("Please choose an option from 1 to 6, or press ESC to exit.")


if __name__ == "__main__":
    main()
