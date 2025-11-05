"""Main entry point for AI Context Agent application."""

import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from config.settings import get_settings


def main() -> int:
    """Main application entry point.
    
    Returns:
        int: Exit code
    """
    # Load settings
    settings = get_settings()
    
    # Validate API key
    if not settings.validate_api_key():
        print("Error: GEMINI_API_KEY not found or invalid.")
        print("Please set your API key in the .env file.")
        return 1
    
    # Create Qt application
    app = QApplication(sys.argv)
    app.setApplicationName(settings.app_name)
    app.setApplicationVersion(settings.app_version)
    
    # TODO: Initialize and show main window
    # from ui.main_window import MainWindow
    # window = MainWindow()
    # window.show()
    
    print(f"{settings.app_name} v{settings.app_version}")
    print("Application initialized successfully!")
    print("Note: UI components will be implemented in subsequent tasks.")
    
    # For now, just exit successfully
    return 0


if __name__ == "__main__":
    sys.exit(main())
