"""
Screen recording module for capturing screen activity.
Provides video recording capabilities with configurable quality.
"""
import os
import time
import threading
from datetime import datetime
from typing import Optional
import cv2
import numpy as np
from mss import mss
from PIL import Image
from config import config
from logger import logger


class ScreenRecorder:
    """Screen recorder for capturing screen activity."""
    
    def __init__(self):
        """Initialize screen recorder."""
        self.recording = False
        self.recording_thread = None
        self.output_file = None
        self.video_writer = None
        self.fps = config.get('recording.fps', 10)
        self.output_dir = config.get('recording.output_dir', 'recordings')
        self.format = config.get('recording.format', 'mp4')
        
        # Create output directory
        os.makedirs(self.output_dir, exist_ok=True)
        
        logger.info("Screen recorder initialized")
    
    def start_recording(self, output_file: Optional[str] = None, 
                       region: Optional[tuple] = None):
        """
        Start screen recording.
        
        Args:
            output_file: Output file path (auto-generated if None)
            region: Region to record (x, y, width, height) or None for full screen
        """
        if self.recording:
            logger.warning("Recording already in progress")
            return
        
        # Generate output file name if not provided
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = os.path.join(
                self.output_dir, 
                f"recording_{timestamp}.{self.format}"
            )
        
        self.output_file = output_file
        self.recording = True
        
        # Start recording in separate thread
        self.recording_thread = threading.Thread(
            target=self._record_screen,
            args=(region,),
            daemon=True
        )
        self.recording_thread.start()
        
        logger.info(f"Started screen recording: {output_file}")
    
    def stop_recording(self):
        """Stop screen recording."""
        if not self.recording:
            logger.warning("No recording in progress")
            return
        
        self.recording = False
        
        # Wait for recording thread to finish
        if self.recording_thread:
            self.recording_thread.join(timeout=5.0)
        
        # Release video writer
        if self.video_writer:
            self.video_writer.release()
            self.video_writer = None
        
        logger.info(f"Stopped screen recording: {self.output_file}")
        return self.output_file
    
    def _record_screen(self, region: Optional[tuple] = None):
        """
        Internal method to record screen.
        
        Args:
            region: Region to record or None for full screen
        """
        try:
            with mss() as sct:
                # Get screen dimensions
                if region:
                    monitor = {
                        "top": region[1],
                        "left": region[0],
                        "width": region[2],
                        "height": region[3]
                    }
                else:
                    monitor = sct.monitors[1]  # Primary monitor
                
                # Setup video writer
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                self.video_writer = cv2.VideoWriter(
                    self.output_file,
                    fourcc,
                    self.fps,
                    (monitor['width'], monitor['height'])
                )
                
                frame_duration = 1.0 / self.fps
                frame_count = 0
                start_time = time.time()
                
                while self.recording:
                    frame_start = time.time()
                    
                    # Capture screen
                    screenshot = sct.grab(monitor)
                    
                    # Convert to numpy array
                    frame = np.array(screenshot)
                    
                    # Convert BGRA to BGR
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                    
                    # Write frame
                    self.video_writer.write(frame)
                    
                    frame_count += 1
                    
                    # Maintain frame rate
                    elapsed = time.time() - frame_start
                    sleep_time = frame_duration - elapsed
                    if sleep_time > 0:
                        time.sleep(sleep_time)
                
                # Log statistics
                total_duration = time.time() - start_time
                logger.info(
                    f"Recording completed: {frame_count} frames in {total_duration:.2f}s "
                    f"({frame_count/total_duration:.2f} fps)"
                )
                
        except Exception as e:
            logger.log_error_with_trace(e)
            self.recording = False
    
    def is_recording(self) -> bool:
        """
        Check if recording is in progress.
        
        Returns:
            True if recording, False otherwise
        """
        return self.recording
    
    def take_screenshot(self, output_file: Optional[str] = None,
                       region: Optional[tuple] = None) -> Optional[str]:
        """
        Take a screenshot.
        
        Args:
            output_file: Output file path (auto-generated if None)
            region: Region to capture (x, y, width, height) or None for full screen
            
        Returns:
            Path to saved screenshot or None if failed
        """
        try:
            # Generate output file name if not provided
            if output_file is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                screenshots_dir = os.path.join(self.output_dir, 'screenshots')
                os.makedirs(screenshots_dir, exist_ok=True)
                output_file = os.path.join(screenshots_dir, f"screenshot_{timestamp}.png")
            
            with mss() as sct:
                # Get screen dimensions
                if region:
                    monitor = {
                        "top": region[1],
                        "left": region[0],
                        "width": region[2],
                        "height": region[3]
                    }
                else:
                    monitor = sct.monitors[1]  # Primary monitor
                
                # Capture screen
                screenshot = sct.grab(monitor)
                
                # Convert to PIL Image and save
                img = Image.frombytes('RGB', screenshot.size, screenshot.bgra, 'raw', 'BGRX')
                img.save(output_file)
                
                logger.info(f"Screenshot saved: {output_file}")
                return output_file
                
        except Exception as e:
            logger.log_error_with_trace(e)
            return None
    
    def get_screen_info(self) -> dict:
        """
        Get information about available screens.
        
        Returns:
            Dictionary with screen information
        """
        try:
            with mss() as sct:
                monitors = sct.monitors
                return {
                    'count': len(monitors) - 1,  # Exclude "all monitors" entry
                    'monitors': [
                        {
                            'index': i,
                            'left': m['left'],
                            'top': m['top'],
                            'width': m['width'],
                            'height': m['height']
                        }
                        for i, m in enumerate(monitors) if i > 0
                    ]
                }
        except Exception as e:
            logger.log_error_with_trace(e)
            return {'count': 0, 'monitors': []}


# Global screen recorder instance
screen_recorder = ScreenRecorder()
