"""Student management operations."""

from datetime import datetime
from database import execute_query


def add_student(name, roll_number, class_name):
    """Add a new student to the database."""
    try:
        execute_query(
            "INSERT INTO students (name, roll_number, class) VALUES (?, ?, ?)",
            (name, roll_number, class_name)
        )
        print(f"\n✓ Student '{name}' added successfully!")
        return True
    except Exception as e:
        print(f"\n✗ Error adding student: {e}")
        return False


def view_all_students():
    """Display all students in a formatted table."""
    students = execute_query(
        "SELECT * FROM students ORDER BY class, roll_number",
        fetchall=True
    )

    if not students:
        print("\nNo students found. Add some students first!")
        return

    print("\n" + "=" * 80)
    print(f"{'ID':<5} {'NAME':<25} {'ROLL NO':<15} {'CLASS':<10} {'CREATED AT':<20}")
    print("=" * 80)
    for student in students:
        print(f"{student['id']:<5} {student['name']:<25} {student['roll_number']:<15} {student['class']:<10} {student['created_at']:<20}")
    print("=" * 80)
    print(f"Total Students: {len(students)}")


def search_student(search_term):
    """Search students by name or roll number."""
    students = execute_query(
        "SELECT * FROM students WHERE name LIKE ? OR roll_number LIKE ?",
        (f'%{search_term}%', f'%{search_term}%'),
        fetchall=True
    )

    if not students:
        print(f"\nNo students found matching '{search_term}'")
        return []

    print(f"\nSearch Results for '{search_term}':")
    print("-" * 60)
    for s in students:
        print(f"  ID: {s['id']} | {s['name']} | Roll: {s['roll_number']} | Class: {s['class']}")

    return students


def get_student_by_id(student_id):
    """Get student details by ID."""
    return execute_query(
        "SELECT * FROM students WHERE id = ?",
        (student_id,),
        fetch=True
    )


def get_student_by_roll(roll_number):
    """Get student details by roll number."""
    return execute_query(
        "SELECT * FROM students WHERE roll_number = ?",
        (roll_number,),
        fetch=True
    )


def update_student(student_id, name=None, roll_number=None, class_name=None):
    """Update student information."""
    updates = []
    params = []

    if name:
        updates.append("name = ?")
        params.append(name)
    if roll_number:
        updates.append("roll_number = ?")
        params.append(roll_number)
    if class_name:
        updates.append("class = ?")
        params.append(class_name)

    if not updates:
        print("No fields to update!")
        return False

    params.append(student_id)
    query = f"UPDATE students SET {', '.join(updates)} WHERE id = ?"

    try:
        execute_query(query, tuple(params))
        print("\n✓ Student updated successfully!")
        return True
    except Exception as e:
        print(f"\n✗ Error updating student: {e}")
        return False


def delete_student(student_id):
    """Delete a student and their attendance records."""
    confirm = input("Are you sure? This will delete all attendance records (y/n): ")
    if confirm.lower() != 'y':
        print("Cancelled.")
        return False

    try:
        execute_query("DELETE FROM attendance WHERE student_id = ?", (student_id,))
        execute_query("DELETE FROM students WHERE id = ?", (student_id,))
        print("\n✓ Student and related records deleted!")
        return True
    except Exception as e:
        print(f"\n✗ Error deleting student: {e}")
        return False


def get_student_count():
    """Get total number of students."""
    result = execute_query("SELECT COUNT(*) as count FROM students", fetch=True)
    return result['count'] if result else 0


def get_all_students():
    """Get all students as a list of dictionaries."""
    students = execute_query("SELECT id, name, roll_number, class FROM students ORDER BY class, roll_number", fetchall=True)
    return [dict(s) for s in students]