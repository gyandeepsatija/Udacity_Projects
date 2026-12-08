#!/usr/bin/env python3
"""
Notes Database Manager
Handles all notes and reminders persistence using SQLite.
Provides CRUD operations for notes and reminders.
"""

import sqlite3
import os
from datetime import datetime
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class NotesDatabase:
    def __init__(self, db_path=None):
        if db_path is None:
            # Use home directory for database
            home = Path.home()
            db_path = home / '.homebot' / 'notes.db'
            db_path.parent.mkdir(parents=True, exist_ok=True)

        self.db_path = str(db_path)
        self._init_database()

    def _init_database(self):
        """Initialize database with tables if they don't exist"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Create notes table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    tags TEXT,
                    archived INTEGER DEFAULT 0
                )
            ''')

            # Create reminders table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    reminder_time TIMESTAMP NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed INTEGER DEFAULT 0
                )
            ''')

            conn.commit()
            conn.close()
            logger.info(f"Database initialized at {self.db_path}")

        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            raise

    def save_note(self, content, tags=None):
        """Save a new note"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO notes (content, tags)
                VALUES (?, ?)
            ''', (content, tags))

            conn.commit()
            note_id = cursor.lastrowid
            conn.close()

            logger.info(f"Note saved with ID {note_id}")
            return {
                'id': note_id,
                'content': content,
                'tags': tags,
                'created_at': datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error saving note: {e}")
            raise

    def get_notes(self, limit=None, archived=False):
        """Retrieve notes from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            query = 'SELECT * FROM notes WHERE archived = ?'
            params = [1 if archived else 0]

            if limit:
                query += ' LIMIT ?'
                params.append(limit)

            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()

            notes = []
            for row in rows:
                notes.append({
                    'id': row['id'],
                    'content': row['content'],
                    'created_at': row['created_at'],
                    'tags': row['tags']
                })

            return notes

        except Exception as e:
            logger.error(f"Error retrieving notes: {e}")
            raise

    def search_notes(self, query):
        """Search notes by content"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            search_term = f"%{query}%"
            cursor.execute('''
                SELECT * FROM notes
                WHERE content LIKE ? AND archived = 0
                ORDER BY created_at DESC
            ''', (search_term,))

            rows = cursor.fetchall()
            conn.close()

            notes = []
            for row in rows:
                notes.append({
                    'id': row['id'],
                    'content': row['content'],
                    'created_at': row['created_at'],
                    'tags': row['tags']
                })

            return notes

        except Exception as e:
            logger.error(f"Error searching notes: {e}")
            raise

    def delete_note(self, note_id):
        """Delete a note by ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('UPDATE notes SET archived = 1 WHERE id = ?', (note_id,))
            conn.commit()
            conn.close()

            logger.info(f"Note {note_id} archived")
            return True

        except Exception as e:
            logger.error(f"Error deleting note: {e}")
            raise

    def save_reminder(self, content, reminder_time):
        """Save a new reminder"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO reminders (content, reminder_time)
                VALUES (?, ?)
            ''', (content, reminder_time.isoformat()))

            conn.commit()
            reminder_id = cursor.lastrowid
            conn.close()

            logger.info(f"Reminder saved with ID {reminder_id}")
            return {
                'id': reminder_id,
                'content': content,
                'reminder_time': reminder_time.isoformat(),
                'created_at': datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error saving reminder: {e}")
            raise

    def get_active_reminders(self):
        """Get all active (not completed) reminders"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            now = datetime.now().isoformat()
            cursor.execute('''
                SELECT * FROM reminders
                WHERE completed = 0 AND reminder_time >= ?
                ORDER BY reminder_time ASC
            ''', (now,))

            rows = cursor.fetchall()
            conn.close()

            reminders = []
            for row in rows:
                reminders.append({
                    'id': row['id'],
                    'content': row['content'],
                    'reminder_time': row['reminder_time'],
                    'created_at': row['created_at']
                })

            return reminders

        except Exception as e:
            logger.error(f"Error retrieving reminders: {e}")
            raise

    def get_due_reminders(self):
        """Get reminders that are due now"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            now = datetime.now().isoformat()
            cursor.execute('''
                SELECT * FROM reminders
                WHERE completed = 0 AND reminder_time <= ?
                ORDER BY reminder_time ASC
            ''', (now,))

            rows = cursor.fetchall()
            conn.close()

            reminders = []
            for row in rows:
                reminders.append({
                    'id': row['id'],
                    'content': row['content'],
                    'reminder_time': row['reminder_time'],
                    'created_at': row['created_at']
                })

            return reminders

        except Exception as e:
            logger.error(f"Error retrieving due reminders: {e}")
            raise

    def mark_reminder_done(self, reminder_id):
        """Mark a reminder as completed"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute(
                'UPDATE reminders SET completed = 1 WHERE id = ?',
                (reminder_id,)
            )

            conn.commit()
            conn.close()

            logger.info(f"Reminder {reminder_id} marked as completed")
            return True

        except Exception as e:
            logger.error(f"Error marking reminder done: {e}")
            raise

    def delete_reminder(self, reminder_id):
        """Delete a reminder by ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('DELETE FROM reminders WHERE id = ?', (reminder_id,))
            conn.commit()
            conn.close()

            logger.info(f"Reminder {reminder_id} deleted")
            return True

        except Exception as e:
            logger.error(f"Error deleting reminder: {e}")
            raise

    def get_stats(self):
        """Get database statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('SELECT COUNT(*) FROM notes WHERE archived = 0')
            note_count = cursor.fetchone()[0]

            cursor.execute('SELECT COUNT(*) FROM reminders WHERE completed = 0')
            reminder_count = cursor.fetchone()[0]

            conn.close()

            return {
                'notes': note_count,
                'active_reminders': reminder_count
            }

        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            raise
