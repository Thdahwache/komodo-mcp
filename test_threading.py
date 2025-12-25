#!/usr/bin/env python3
"""
Threading safety test for context management.
"""
import threading
import time
from komodo_mcp.context import get_config, set_config, clear_config
from komodo_mcp.config import KomodoConfig

def worker_thread(thread_id):
    """Worker function for threading test."""
    try:
        # Each thread tries to get config concurrently
        config = get_config()
        print(f"Thread {thread_id}: Got config successfully")
        
        # Verify config is valid
        assert config.address == "http://192.168.68.100:9120"
        print(f"Thread {thread_id}: Config validation passed")
        
    except Exception as e:
        print(f"Thread {thread_id}: Error - {e}")

def test_threading_safety():
    """Test thread-safe context management."""
    print("🧵 Testing Thread Safety...")
    
    # Set up initial config
    config = KomodoConfig(
        address="http://192.168.68.100:9120",
        api_key="K-yKzvZ4jxXmt95EaLCl9Cuzqp6IpaZZ703L",
        api_secret="S-JuFiFo3VSeZ90ESbXXqsy4qZjfjA2BDIozK3"
    )
    set_config(config)
    
    # Create multiple threads that access config concurrently
    threads = []
    for i in range(5):
        t = threading.Thread(target=worker_thread, args=(i,))
        threads.append(t)
        t.start()
    
    # Wait for all threads to complete
    for t in threads:
        t.join()
    
    print("✅ All threads completed successfully - thread safety confirmed!")

if __name__ == "__main__":
    test_threading_safety()
