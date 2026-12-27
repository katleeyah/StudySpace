
# StudySpace

StudySpace is a student productivity and academic management web application built to help students organise their academic activities in one place.

It provides tools for managing courses, assignments, study sessions, notes, class timetables, and academic progress.

## Features

### 1. Dashboard
- View academic activities and progress.
- Track courses and assignments.
- View upcoming deadlines.
- Access important sections quickly.

### 2. Course Management
- Add, view, edit, and delete courses.
- Organise course information.
- Manage lecturers and course topics.
- Track topic completion.

### 3. Assignment Management
- Create and manage assignments.
- Set deadlines and priorities.
- Track assignment status.
- Identify overdue assignments.
- Filter assignments.

### 4. Study Planner
- Schedule study sessions.
- Track study duration.
- Use the study timer.
- Monitor completed sessions.

### 5. Calendar
- View academic activities by date.
- Track assignment deadlines and study sessions.

### 6. Notes
- Create, edit, search, and delete notes.
- Organise notes for academic use.

### 7. Timetable
- Create and manage class schedules.
- View classes by day and time.

### 8. Progress Tracking
- Monitor completed assignments.
- Track study sessions.
- View academic statistics.

### 9. Notifications and Reminders
- Receive in-app notifications.
- Manage reminders.
- Mark notifications as read.

### 10. Account Settings
- Update profile information.
- Change passwords.
- Select light or dark mode.
- Manage notification preferences.

## Technologies Used

- Python
- Flask
- HTML5
- CSS3
- JavaScript
- SQLite
- Flask-SQLAlchemy
- Flask-Login
- Git and GitHub

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/katleeyah/StudySpace.git
```

### 2. Open the Project Folder

```bash
cd StudySpace
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project root and add:

```text
SECRET_KEY=your-secret-key
```

Generate a secure key using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Use the generated value as your secret key.

### 7. Run the Application

```bash
python run.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## Database

StudySpace uses SQLite to store application data.

The database is created and managed through Flask-SQLAlchemy and Flask-Migrate.

## Security

- Passwords are securely hashed.
- Login is required to access protected pages.
- User information is managed through authenticated sessions.
- Secret configuration values are stored in environment variables.

## Project Purpose

StudySpace was developed as a practical software engineering project to improve academic organisation and student productivity.

## Author

Developed as a student software engineering project.
