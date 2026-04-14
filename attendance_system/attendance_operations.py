"""Attendance tracking operations."""

from datetime import datetime, date
from database import execute_query


def mark_attendance(student_id, attendance_date, status, marked_by="System"):
    """Mark attendance for a student on a specific date."""
    try:
        execute_query(
            """INSERT OR REPLACE INTO attendance
               (student_id, date, status, marked_by)
               VALUES (?, ?, ?, ?)""",
            (student_id, attendance_date, status, marked_by)
        )
        print(f"\n✓ Attendance marked as {status} for student ID {student_id} on {attendance_date}")
        return True
    except Exception as e:
        print(f"\n✗ Error marking attendance: {e}")
        return False


def mark_bulk_attendance(attendance_records, marked_by="System"):
    """Mark attendance for multiple students at once.

    Args:
        attendance_records: List of tuples (student_id, date, status)
    """
    success_count = 0
    for student_id, attendance_date, status in attendance_records:
        try:
            execute_query(
                """INSERT OR REPLACE INTO attendance
                   (student_id, date, status, marked_by)
                   VALUES (?, ?, ?, ?)""",
                (student_id, attendance_date, status, marked_by)
            )
            success_count += 1
        except Exception as e:
            print(f"✗ Error for student ID {student_id}: {e}")

    print(f"\n✓ Successfully marked attendance for {success_count}/{len(attendance_records)} students")
    return success_count


def get_attendance_by_date(attendance_date):
    """Get all attendance records for a specific date."""
    records = execute_query(
        """SELECT a.*, s.name, s.roll_number, s.class
           FROM attendance a
           JOIN students s ON a.student_id = s.id
           WHERE a.date = ?
           ORDER BY s.class, s.roll_number""",
        (attendance_date,),
        fetchall=True
    )
    return [dict(r) for r in records] if records else []


def get_attendance_by_student(student_id):
    """Get all attendance records for a specific student."""
    records = execute_query(
        """SELECT a.*, s.name, s.roll_number, s.class
           FROM attendance a
           JOIN students s ON a.student_id = s.id
           WHERE a.student_id = ?
           ORDER BY a.date DESC""",
        (student_id,),
        fetchall=True
    )
    return [dict(r) for r in records] if records else []


def get_attendance_by_status(status, start_date=None, end_date=None):
    """Get attendance records filtered by status and optionally by date range."""
    query = """SELECT a.*, s.name, s.roll_number, s.class
               FROM attendance a
               JOIN students s ON a.student_id = s.id
               WHERE a.status = ?"""
    params = [status]

    if start_date:
        query += " AND a.date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND a.date <= ?"
        params.append(end_date)

    query += " ORDER BY a.date DESC, s.class, s.roll_number"

    records = execute_query(query, tuple(params), fetchall=True)
    return [dict(r) for r in records] if records else []


def get_attendance_report(start_date=None, end_date=None, class_filter=None):
    """Generate an attendance report with statistics."""
    query = """SELECT
                   s.id as student_id,
                   s.name,
                   s.roll_number,
                   s.class,
                   COUNT(a.id) as total_days,
                   SUM(CASE WHEN a.status = 'PRESENT' THEN 1 ELSE 0 END) as present,
                   SUM(CASE WHEN a.status = 'ABSENT' THEN 1 ELSE 0 END) as absent,
                   SUM(CASE WHEN a.status = 'LATE' THEN 1 ELSE 0 END) as late,
                   SUM(CASE WHEN a.status = 'LEAVE' THEN 1 ELSE 0 END) as leave
               FROM students s
               LEFT JOIN attendance a ON s.id = a.student_id"""
    params = []

    where_clauses = []
    if start_date:
        where_clauses.append("a.date >= ?")
        params.append(start_date)
    if end_date:
        where_clauses.append("a.date <= ?")
        params.append(end_date)
    if class_filter:
        where_clauses.append("s.class = ?")
        params.append(class_filter)

    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)

    query += " GROUP BY s.id ORDER BY s.class, s.roll_number"

    records = execute_query(query, tuple(params) if params else None, fetchall=True)
    return [dict(r) for r in records] if records else []


def view_attendance_report(start_date=None, end_date=None, class_filter=None):
    """Display attendance report in a formatted table."""
    report = get_attendance_report(start_date, end_date, class_filter)

    if not report:
        print("\nNo attendance records found for the specified criteria.")
        return

    print("\n" + "=" * 110)
    print(f"{'NAME':<20} {'ROLL NO':<12} {'CLASS':<8} {'PRESENT':<8} {'ABSENT':<8} {'LATE':<8} {'LEAVE':<8} {'TOTAL':<8}")
    print("=" * 110)

    for row in report:
        total = row['present'] + row['absent'] + row['late'] + row['leave']
        print(f"{row['name']:<20} {row['roll_number']:<12} {row['class']:<8} "
              f"{row['present'] or 0:<8} {row['absent'] or 0:<8} {row['late'] or 0:<8} "
              f"{row['leave'] or 0:<8} {total:<8}")
    print("=" * 110)


def display_attendance_records(records, title="Attendance Records"):
    """Display a list of attendance records in formatted table."""
    if not records:
        print("\nNo records found.")
        return

    print(f"\n{title}")
    print("=" * 100)
    print(f"{'DATE':<12} {'STUDENT':<20} {'ROLL NO':<12} {'CLASS':<8} {'STATUS':<10} {'MARKED BY':<15}")
    print("-" * 100)

    for r in records:
        date_str = r.get('date') if isinstance(r.get('date'), str) else str(r.get('date', ''))
        print(f"{date_str:<12} {r.get('name', ''):<20} {r.get('roll_number', ''):<12} "
              f"{r.get('class', ''):<8} {r.get('status', ''):<10} {r.get('marked_by', ''):<15}")
    print("-" * 100)
    print(f"Total Records: {len(records)}")


def export_report_to_file(filename, start_date=None, end_date=None, class_filter=None):
    """Export attendance report to a text file."""
    report = get_attendance_report(start_date, end_date, class_filter)

    if not report:
        print("\nNo records to export.")
        return False

    try:
        with open(filename, 'w') as f:
            f.write("ATTENDANCE REPORT\n")
            f.write("=" * 80 + "\n")

            if start_date:
                f.write(f"Start Date: {start_date}\n")
            if end_date:
                f.write(f"End Date: {end_date}\n")
            if class_filter:
                f.write(f"Class: {class_filter}\n")

            f.write("=" * 80 + "\n\n")
            f.write(f"{'NAME':<20} {'ROLL NO':<12} {'CLASS':<8} "
                    f"{'PRESENT':<8} {'ABSENT':<8} {'LATE':<8} {'LEAVE':<8} {'TOTAL':<8}\n")
            f.write("-" * 80 + "\n")

            for row in report:
                total = row['present'] + row['absent'] + row['late'] + row['leave']
                f.write(f"{row['name']:<20} {row['roll_number']:<12} {row['class']:<8} "
                        f"{row['present'] or 0:<8} {row['absent'] or 0:<8} {row['late'] or 0:<8} "
                        f"{row['leave'] or 0:<8} {total:<8}\n")

            f.write("-" * 80 + "\n")
            f.write(f"Report generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        print(f"\n✓ Report exported to '{filename}'")
        return True
    except Exception as e:
        print(f"\n✗ Error exporting report: {e}")
        return False


def get_date_summary(attendance_date):
    """Get summary statistics for a specific date."""
    records = get_attendance_by_date(attendance_date)

    if not records:
        return None

    summary = {'date': attendance_date, 'total': len(records)}
    for status in ['PRESENT', 'ABSENT', 'LATE', 'LEAVE']:
        summary[status] = sum(1 for r in records if r.get('status') == status)

    return summary


def display_daily_summary(attendance_date):
    """Display summary of attendance for a specific date."""
    summary = get_date_summary(attendance_date)

    if not summary:
        print(f"\nNo attendance records found for {attendance_date}")
        return

    print(f"\nAttendance Summary for {attendance_date}")
    print("-" * 40)
    print(f"  Total Students: {summary['total']}")
    print(f"  Present: {summary['PRESENT']}")
    print(f"  Absent: {summary['ABSENT']}")
    print(f"  Late: {summary['LATE']}")
    print(f"  Leave: {summary['LEAVE']}")
