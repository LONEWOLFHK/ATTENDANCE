"""Attendance Management System - Main Entry Point."""

import os
import sys
from datetime import date, datetime

from database import init_database
from student_operations import (
    add_student, view_all_students, search_student,
    get_student_by_id, update_student, delete_student, get_all_students
)
from attendance_operations import (
    mark_attendance, mark_bulk_attendance,
    get_attendance_by_date, get_attendance_by_student, get_attendance_by_status,
    view_attendance_report, display_attendance_records, export_report_to_file,
    display_daily_summary
)


def clear_screen():
    """Clear the console screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header(title):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_menu():
    """Display the main menu."""
    print("\n" + "-" * 60)
    print("  ATTENDANCE MANAGEMENT SYSTEM")
    print("-" * 60)
    print("  1. Student Management")
    print("  2. Mark Attendance")
    print("  3. View Reports")
    print("  4. Export Report")
    print("  5. Exit")
    print("-" * 60)


def student_menu():
    """Student management submenu."""
    while True:
        print("\n" + "-" * 50)
        print("  STUDENT MANAGEMENT")
        print("-" * 50)
        print("  1. Add New Student")
        print("  2. View All Students")
        print("  3. Search Student")
        print("  4. Update Student")
        print("  5. Delete Student")
        print("  6. Back to Main Menu")
        print("-" * 50)

        choice = input("  Enter choice (1-6): ").strip()

        if choice == '1':
            name = input("  Enter student name: ").strip()
            roll = input("  Enter roll number: ").strip()
            class_name = input("  Enter class: ").strip()
            if name and roll and class_name:
                add_student(name, roll, class_name)
            else:
                print("  All fields are required!")

        elif choice == '2':
            view_all_students()

        elif choice == '3':
            term = input("  Enter name or roll number to search: ").strip()
            if term:
                search_student(term)
            else:
                print("  Please enter a search term!")

        elif choice == '4':
            view_all_students()
            sid = input("\n  Enter student ID to update: ").strip()
            if sid.isdigit():
                student = get_student_by_id(int(sid))
                if student:
                    print("  Leave fields blank to keep existing values")
                    name = input(f"  New name [{student['name']}]: ").strip()
                    roll = input(f"  New roll number [{student['roll_number']}]: ").strip()
                    class_name = input(f"  New class [{student['class']}]: ").strip()
                    update_student(
                        int(sid),
                        name=name or None,
                        roll_number=roll or None,
                        class_name=class_name or None
                    )
                else:
                    print("  Student not found!")
            else:
                print("  Invalid student ID!")

        elif choice == '5':
            view_all_students()
            sid = input("\n  Enter student ID to delete: ").strip()
            if sid.isdigit():
                delete_student(int(sid))
            else:
                print("  Invalid student ID!")

        elif choice == '6':
            break


def attendance_menu():
    """Attendance marking submenu."""
    print("\n" + "-" * 50)
    print("  MARK ATTENDANCE")
    print("-" * 50)
    print("  1. Mark for Today")
    print("  2. Mark for Specific Date")
    print("  3. Bulk Mark (All Students)")
    print("  4. View Today's Attendance")
    print("  5. Back to Main Menu")
    print("-" * 50)

    choice = input("  Enter choice (1-5): ").strip()

    if choice == '1':
        attendance_date = date.today().isoformat()
        mark_attendance_menu(attendance_date)

    elif choice == '2':
        date_str = input("  Enter date (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
            mark_attendance_menu(date_str)
        except ValueError:
            print("  Invalid date format!")

    elif choice == '3':
        bulk_mark_attendance()

    elif choice == '4':
        attendance_date = date.today().isoformat()
        records = get_attendance_by_date(attendance_date)
        display_attendance_records(records, f"Attendance for {attendance_date}")
        display_daily_summary(attendance_date)


def mark_attendance_menu(attendance_date):
    """Mark attendance for a specific date."""
    students = get_all_students()

    if not students:
        print("  No students found! Add students first.")
        return

    view_all_students()
    print(f"\n  Marking attendance for: {attendance_date}")
    print("  Status: PRESENT (P), ABSENT (A), LATE (L), LEAVE (E)")
    print("-" * 50)

    records = []
    for student in students:
        status = input(f"  {student['name']} ({student['roll_number']}): ").strip().upper()
        if status in ['P', 'PRESENT']:
            status = 'PRESENT'
        elif status in ['A', 'ABSENT']:
            status = 'ABSENT'
        elif status in ['L', 'LATE']:
            status = 'LATE'
        elif status in ['E', 'LEAVE']:
            status = 'LEAVE'
        else:
            print(f"    Invalid, skipping...")
            continue

        records.append((student['id'], attendance_date, status))

    if records:
        mark_bulk_attendance(records)


def bulk_mark_attendance():
    """Bulk mark attendance for all students."""
    students = get_all_students()

    if not students:
        print("  No students found! Add students first.")
        return

    attendance_date = input("  Enter date (YYYY-MM-DD) [today]: ").strip()
    if not attendance_date:
        attendance_date = date.today().isoformat()
    else:
        try:
            datetime.strptime(attendance_date, '%Y-%m-%d')
        except ValueError:
            print("  Invalid date format!")
            return

    status = input("  Mark all as (P)resent, (A)bsent, (L)ate, (LE)ave: ").strip().upper()

    status_map = {'P': 'PRESENT', 'A': 'ABSENT', 'L': 'LATE', 'LE': 'LEAVE'}
    if status not in status_map:
        print("  Invalid status!")
        return

    status = status_map[status]
    records = [(s['id'], attendance_date, status) for s in students]
    mark_bulk_attendance(records)


def reports_menu():
    """Reports submenu."""
    while True:
        print("\n" + "-" * 50)
        print("  ATTENDANCE REPORTS")
        print("-" * 50)
        print("  1. Full Report (All Students)")
        print("  2. Filter by Date Range")
        print("  3. Filter by Class")
        print("  4. Filter by Student")
        print("  5. Filter by Status")
        print("  6. Back to Main Menu")
        print("-" * 50)

        choice = input("  Enter choice (1-6): ").strip()

        if choice == '1':
            view_attendance_report()

        elif choice == '2':
            start = input("  Start date (YYYY-MM-DD): ").strip()
            end = input("  End date (YYYY-MM-DD): ").strip()
            try:
                if start:
                    datetime.strptime(start, '%Y-%m-%d')
                if end:
                    datetime.strptime(end, '%Y-%m-%d')
                view_attendance_report(start, end)
            except ValueError:
                print("  Invalid date format!")

        elif choice == '3':
            class_filter = input("  Enter class: ").strip()
            if class_filter:
                view_attendance_report(class_filter=class_filter)
            else:
                print("  Please enter a class name!")

        elif choice == '4':
            view_all_students()
            sid = input("  Enter student ID: ").strip()
            if sid.isdigit():
                records = get_attendance_by_student(int(sid))
                display_attendance_records(records, f"Attendance for Student ID {sid}")
            else:
                print("  Invalid student ID!")

        elif choice == '5':
            print("  Status: PRESENT (P), ABSENT (A), LATE (L), LEAVE (E)")
            status = input("  Enter status: ").strip().upper()
            status_map = {'P': 'PRESENT', 'A': 'ABSENT', 'L': 'LATE', 'E': 'LEAVE'}
            if status in status_map:
                records = get_attendance_by_status(status_map[status])
                display_attendance_records(records, f"Records with status: {status_map[status]}")
            else:
                print("  Invalid status!")

        elif choice == '6':
            break


def export_menu():
    """Export report submenu."""
    filename = input("  Enter filename: ").strip()

    if not filename:
        print("  Filename is required!")
        return

    if not filename.endswith('.txt'):
        filename += '.txt'

    print("\n  Filters (optional - press Enter to skip):")

    start = input("  Start date (YYYY-MM-DD): ").strip()
    end = input("  End date (YYYY-MM-DD): ").strip()
    class_filter = input("  Class: ").strip()

    try:
        if start:
            datetime.strptime(start, '%Y-%m-%d')
        if end:
            datetime.strptime(end, '%Y-%m-%d')
        export_report_to_file(filename, start or None, end or None, class_filter or None)
    except ValueError:
        print("  Invalid date format!")


def main():
    """Main entry point."""
    init_database()

    while True:
        clear_screen()
        print_menu()
        choice = input("  Enter choice (1-5): ").strip()

        if choice == '1':
            student_menu()

        elif choice == '2':
            attendance_menu()

        elif choice == '3':
            reports_menu()

        elif choice == '4':
            export_menu()

        elif choice == '5':
            print("\n  Thank you for using Attendance Management System!")
            print("  Goodbye!\n")
            sys.exit(0)

        else:
            print("  Invalid choice! Please try again.")


if __name__ == "__main__":
    main()
