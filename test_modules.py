"""
Test script to verify basic functionality of all modules.
This script tests imports and basic initialization without requiring GUI or external services.
"""
import sys
import os

def test_config():
    """Test configuration module."""
    print("Testing config module...")
    try:
        from config import config
        
        # Test getting values
        assert config.get('logging.level') == 'INFO'
        assert config.get('browser.user_agent') == 'PrivateBrowser/1.0'
        
        # Test setting values
        config.set('test.value', 'test_data')
        assert config.get('test.value') == 'test_data'
        
        print("✓ Config module test passed")
        return True
    except Exception as e:
        print(f"✗ Config module test failed: {e}")
        return False


def test_logger():
    """Test logger module."""
    print("\nTesting logger module...")
    try:
        from logger import logger
        
        # Test logging methods
        logger.debug("Test debug message")
        logger.info("Test info message")
        logger.warning("Test warning message")
        logger.log_action("Test Action", {"key": "value"})
        
        print("✓ Logger module test passed")
        return True
    except Exception as e:
        print(f"✗ Logger module test failed: {e}")
        return False


def test_crypto_comm():
    """Test crypto communication module."""
    print("\nTesting crypto_comm module...")
    try:
        from crypto_comm import CryptoComm
        
        # Test initialization
        comm = CryptoComm()
        
        # Test encryption/decryption
        test_data = "Test encrypted data"
        encrypted = comm.encrypt(test_data)
        decrypted = comm.decrypt(encrypted)
        assert decrypted == test_data
        
        comm.close()
        print("✓ Crypto communication module test passed")
        return True
    except Exception as e:
        print(f"✗ Crypto communication module test failed: {e}")
        return False


def test_input_controller():
    """Test input controller module."""
    print("\nTesting input_controller module...")
    try:
        from input_controller import InputController
        
        # Test initialization
        controller = InputController()
        
        # Test screen size
        size = controller.get_screen_size()
        assert size[0] > 0 and size[1] > 0
        
        # Test mouse position
        pos = controller.get_mouse_position()
        assert isinstance(pos[0], int) and isinstance(pos[1], int)
        
        print("✓ Input controller module test passed")
        return True
    except Exception as e:
        print(f"✗ Input controller module test failed: {e}")
        return False


def test_screen_recorder():
    """Test screen recorder module."""
    print("\nTesting screen_recorder module...")
    try:
        from screen_recorder import ScreenRecorder
        
        # Test initialization
        recorder = ScreenRecorder()
        
        # Test screen info
        screen_info = recorder.get_screen_info()
        assert screen_info['count'] >= 0
        
        # Test recording state
        assert not recorder.is_recording()
        
        print("✓ Screen recorder module test passed")
        return True
    except Exception as e:
        print(f"✗ Screen recorder module test failed: {e}")
        return False


def test_main():
    """Test main module imports."""
    print("\nTesting main module...")
    try:
        # Test imports only, don't run the app
        import main
        
        print("✓ Main module test passed")
        return True
    except Exception as e:
        print(f"✗ Main module test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Running module tests...")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("config", test_config()))
    results.append(("logger", test_logger()))
    results.append(("crypto_comm", test_crypto_comm()))
    results.append(("input_controller", test_input_controller()))
    results.append(("screen_recorder", test_screen_recorder()))
    results.append(("main", test_main()))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary:")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for module, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{module:20s}: {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 60)
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
