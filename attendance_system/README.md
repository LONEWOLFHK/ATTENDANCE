# Attendance Management System

A simple Python-based attendance tracking system using SQLite.

## Requirements

- Python 3.8+
- `tabulate` library for formatted tables

## Setup

```bash
pip install tabulate
python main.py
```

## Features

- Add/View Students
- Mark Daily Attendance
- View Attendance Reports
- Filter by Date/Student/Status
- Export Reports to File

## Database Schema

- **students** - id, name, roll_number, class, created_at
- **attendance** - id, student_id, date, status, marked_by, created_at
- **status**: PRESENT, ABSENT, LATE, LEAVE