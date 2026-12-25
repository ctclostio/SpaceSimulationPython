"""
main.py - Entry point for the Solar System simulation

This module initializes the Ursina application and sets up the game environment.
It imports and utilizes the GameManager class to handle the main simulation logic.

Usage:
    python main.py
"""

from ursina import *
from game_manager import GameManager
from ui_manager import UIManager
import sys
import traceback
import logging

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('camera.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    # Initialize game manager and UI manager outside try block for proper cleanup
    game_manager = None
    ui_manager = None
    exit_code = 0
    
    try:
        # Initialize Ursina application with fixed window size
        application = Ursina(
            fullscreen=False,
            borderless=False,
            window_width=1152,  # Integer instead of float
            window_height=648   # 16:9 aspect ratio
        )
        
        # Set up game manager and UI manager
        game_manager = GameManager()
        ui_manager = UIManager()
        
        class GameLoop(Entity):
            last_error = None  # Traceback logged most recently
            
            def update(self):
                """Main game loop update function"""
                try:
                    logger.debug("Update loop running")
                    game_manager.update()
                    ui_manager.update()  # Update UI elements including FPS counter
                    if game_manager.selector.selected_entity:
                        ui_manager.update_selected_info(game_manager.selector.selected_entity)
                    
                    # Handle perspective switching
                    if held_keys['1']:
                        game_manager.camera_manager.perspective.switch_perspective('1')
                    if held_keys['2']:
                        game_manager.camera_manager.perspective.switch_perspective('2')
                    if held_keys['3']:
                        game_manager.camera_manager.perspective.switch_perspective('3')
                except Exception as e:
                    # A broken update fails again every frame, so log it only once
                    details = traceback.format_exc()
                    if details != self.last_error:
                        self.last_error = details
                        logger.error(f"Error in update loop: {str(e)}")
                        logger.error(details)
        
        # Create game loop entity
        game_loop = GameLoop()
                
        def on_shutdown():
            """Cleanup handler for application shutdown"""
            logger.info("Shutting down simulation...")
            if game_manager:
                try:
                    game_manager.cleanup()
                except Exception as e:
                    logger.error(f"Error during cleanup: {str(e)}")
                    logger.error(traceback.format_exc())
            logger.info("Cleanup complete")
            
        # Register cleanup handler
        application.on_shutdown = on_shutdown
        
        # Run the application
        logger.info("Starting application")
        application.run()
        logger.info("Application started")
        
    except Exception as e:
        logger.critical(f"Fatal error: {str(e)}")
        logger.critical(traceback.format_exc())
        exit_code = 1
        
    finally:
        # Ensure cleanup runs even if an error occurred during setup
        if game_manager:
            try:
                game_manager.cleanup()
            except Exception as e:
                logger.error(f"Error during emergency cleanup: {str(e)}")
                logger.error(traceback.format_exc())
    
    # Exit with error code if we caught an exception
    if exit_code:
        sys.exit(exit_code)

if __name__ == "__main__":

    main()