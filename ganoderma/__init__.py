"""
Ganoderma-Setaria: Private Web Browser with Automation
A desktop control program with browser automation and server communication.
"""

__version__ = "1.0.0"
__author__ = "Ganoderma Team"

# Lazy import to avoid loading dependencies at package import time
__all__ = ["main"]


def main():
    """Entry point for the application."""
    from .main import main as _main
    return _main()
