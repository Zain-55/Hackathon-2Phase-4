#!/usr/bin/env python3
"""
In-Memory Python Console Todo Application
A simple console-based todo application that stores data in memory only.
"""

import datetime
import os


class TodoItem:
    """Represents a single todo item."""

    def __init__(self, id, title, description="", status="Pending"):
        """
        Initialize a TodoItem.

        Args:
            id (int): Unique identifier for the todo
            title (str): Title of the todo (required)
            description (str): Description of the todo (optional)
            status (str): Status of the todo ("Pending" or "Completed")
        """
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.created_at = datetime.datetime.now()

    def validate(self):
        """
        Validate the todo item.

        Returns:
            bool: True if valid, False otherwise
        """
        if not self.title or not self.title.strip():
            return False
        if self.status not in ["Pending", "Completed"]:
            return False
        return True


class UserSession:
    """Represents a user session with todos and ID counter."""

    def __init__(self):
        """Initialize a user session."""
        self.todos = []
        self.next_id = 1

    def add_todo(self, title, description=""):
        """
        Add a new todo to the session.

        Args:
            title (str): Title of the todo
            description (str): Description of the todo (optional)

        Returns:
            TodoItem: The created todo item
        """
        if not title or not title.strip():
            raise ValueError("Title cannot be empty")

        todo = TodoItem(self.next_id, title.strip(), description.strip())
        self.todos.append(todo)
        self.next_id += 1
        return todo

    def get_todo_by_id(self, todo_id):
        """
        Get a todo by its ID.

        Args:
            todo_id (int): ID of the todo to retrieve

        Returns:
            TodoItem: The todo item if found, None otherwise
        """
        for todo in self.todos:
            if todo.id == todo_id:
                return todo
        return None

    def update_todo(self, todo_id, title=None, description=None):
        """
        Update an existing todo.

        Args:
            todo_id (int): ID of the todo to update
            title (str, optional): New title for the todo
            description (str, optional): New description for the todo

        Returns:
            bool: True if update was successful, False otherwise
        """
        todo = self.get_todo_by_id(todo_id)
        if not todo:
            return False

        if title is not None:
            if title.strip():
                todo.title = title.strip()
            else:
                raise ValueError("Title cannot be empty")

        if description is not None:
            todo.description = description.strip()

        return True

    def mark_completed(self, todo_id):
        """
        Mark a todo as completed.

        Args:
            todo_id (int): ID of the todo to mark as completed

        Returns:
            bool: True if marking was successful, False otherwise
        """
        todo = self.get_todo_by_id(todo_id)
        if not todo:
            return False

        if todo.status == "Completed":
            return False  # Already completed

        todo.status = "Completed"
        return True

    def delete_todo(self, todo_id):
        """
        Delete a todo by its ID.

        Args:
            todo_id (int): ID of the todo to delete

        Returns:
            bool: True if deletion was successful, False otherwise
        """
        for i, todo in enumerate(self.todos):
            if todo.id == todo_id:
                del self.todos[i]
                return True
        return False

    def get_all_todos(self):
        """
        Get all todos in the session.

        Returns:
            list: List of all todo items
        """
        return self.todos


def main():
    """Main function to run the todo application."""
    print("Welcome to the Todo Application!")
    print("This is a simple console-based todo app with in-memory storage.")
    print()

    # Initialize the user session
    session = UserSession()

    # Main menu loop
    while True:
        display_main_menu()
        choice = input("Please select an option (1-6): ").strip()

        # Validate menu choice is a number between 1-6
        if choice in ["1", "2", "3", "4", "5", "6"]:
            if choice == "1":
                add_todo_menu(session)
            elif choice == "2":
                view_all_todos_menu(session)
            elif choice == "3":
                update_todo_menu(session)
            elif choice == "4":
                mark_completed_menu(session)
            elif choice == "5":
                delete_todo_menu(session)
            elif choice == "6":
                exit_menu()
                break
        else:
            print("Invalid choice. Please enter a number between 1 and 6.")
            print()


def display_main_menu():
    """Display the main menu options."""
    print("\n" + "="*50)
    print("           TODO APPLICATION - MAIN MENU")
    print("="*50)
    print("1. Add a new todo item")
    print("2. View all todo items")
    print("3. Update an existing todo item")
    print("4. Mark a todo item as completed")
    print("5. Delete a todo item")
    print("6. Exit the application")
    print("-"*50)


def add_todo_menu(session):
    """Handle adding a new todo item."""
    print("\n--- Add New Todo ---")

    # Get title from user
    title = input("Enter the title for the new todo: ").strip()

    # Validate title
    if not title:
        print("Error: Title cannot be empty.")
        input("Press Enter to return to the main menu...")
        return

    # Get optional description
    description = input("Enter an optional description (or press Enter to skip): ").strip()

    try:
        # Add the todo to the session
        new_todo = session.add_todo(title, description)
        print(f"Success: Todo added with ID {new_todo.id}")
    except ValueError as e:
        print(f"Error: {e}")

    input("Press Enter to return to the main menu...")


def view_all_todos_menu(session):
    """Handle viewing all todo items."""
    print("\n--- All Todo Items ---")

    todos = session.get_all_todos()

    if not todos:
        print("No todos found.")
    else:
        print(f"{'ID':<3} {'Title':<20} {'Status':<12} {'Created At':<20} {'Description'}")
        print("-" * 80)
        for todo in todos:
            created_at_str = todo.created_at.strftime("%Y-%m-%d %H:%M")
            title = todo.title if len(todo.title) < 20 else todo.title[:17] + "..."
            description = todo.description if len(todo.description) < 30 else todo.description[:27] + "..."
            print(f"{todo.id:<3} {title:<20} {todo.status:<12} {created_at_str:<20} {description}")

    input("\nPress Enter to return to the main menu...")


def mark_completed_menu(session):
    """Handle marking a todo as completed."""
    print("\n--- Mark Todo as Completed ---")

    if not session.get_all_todos():
        print("No todos available to mark as completed.")
        input("Press Enter to return to the main menu...")
        return

    # Get todo ID from user
    try:
        todo_id_str = input("Enter the ID of the todo to mark as completed: ").strip()
        todo_id = int(todo_id_str)
    except ValueError:
        print("Error: Please enter a valid numeric ID.")
        input("Press Enter to return to the main menu...")
        return

    # Attempt to mark as completed
    success = session.mark_completed(todo_id)

    if success:
        print(f"Success: Todo with ID {todo_id} marked as completed.")
    else:
        print(f"Error: Todo with ID {todo_id} not found or already completed.")

    input("Press Enter to return to the main menu...")


def update_todo_menu(session):
    """Handle updating an existing todo item."""
    print("\n--- Update Todo Item ---")

    if not session.get_all_todos():
        print("No todos available to update.")
        input("Press Enter to return to the main menu...")
        return

    # Get todo ID from user
    try:
        todo_id_str = input("Enter the ID of the todo to update: ").strip()
        todo_id = int(todo_id_str)
    except ValueError:
        print("Error: Please enter a valid numeric ID.")
        input("Press Enter to return to the main menu...")
        return

    # Check if todo exists
    todo = session.get_todo_by_id(todo_id)
    if not todo:
        print(f"Error: Todo with ID {todo_id} not found.")
        input("Press Enter to return to the main menu...")
        return

    # Get new title (or keep current if empty input)
    new_title_input = input(f"Enter new title (current: '{todo.title}', press Enter to keep current): ").strip()
    new_title = new_title_input if new_title_input else None

    # Get new description (or keep current if empty input)
    new_description_input = input(f"Enter new description (current: '{todo.description}', press Enter to keep current): ").strip()
    new_description = new_description_input if new_description_input else None

    try:
        # Perform the update
        success = session.update_todo(todo_id, new_title, new_description)

        if success:
            print(f"Success: Todo with ID {todo_id} updated.")
        else:
            print(f"Error: Failed to update todo with ID {todo_id}.")
    except ValueError as e:
        print(f"Error: {e}")

    input("Press Enter to return to the main menu...")


def delete_todo_menu(session):
    """Handle deleting a todo item."""
    print("\n--- Delete Todo Item ---")

    if not session.get_all_todos():
        print("No todos available to delete.")
        input("Press Enter to return to the main menu...")
        return

    # Get todo ID from user
    try:
        todo_id_str = input("Enter the ID of the todo to delete: ").strip()
        todo_id = int(todo_id_str)
    except ValueError:
        print("Error: Please enter a valid numeric ID.")
        input("Press Enter to return to the main menu...")
        return

    # Attempt to delete the todo
    success = session.delete_todo(todo_id)

    if success:
        print(f"Success: Todo with ID {todo_id} deleted.")
    else:
        print(f"Error: Todo with ID {todo_id} not found.")

    input("Press Enter to return to the main menu...")


def exit_menu():
    """Handle application exit."""
    print("\nThank you for using the Todo Application!")
    print("Goodbye!")


if __name__ == "__main__":
    main()