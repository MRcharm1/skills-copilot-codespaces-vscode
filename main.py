#!/usr/bin/env python3
"""
Jarvis - AI Real-time Voice & Text Assistant
Main entry point for the application
"""

import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from core.logger import setup_logger
from config.settings import load_config
from ui.main_window import MainWindow

logger = setup_logger(__name__)


def main():
    """Main application entry point"""
    try:
        logger.info("Starting Jarvis AI Assistant...")
        
        # Load configuration
        config = load_config()
        logger.info(f"Configuration loaded: Language={config.language}, Theme={config.theme}")
        
        # Initialize and run main window
        app = MainWindow(config)
        logger.info("Main window initialized")
        
        # Start the application
        app.run()
        
    except Exception as e:
        logger.error(f"Failed to start Jarvis: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()