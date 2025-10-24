import os
import time
import threading

class FileLock:
    """
    A simple file-based lock for synchronizing access across multiple processes.
    It creates a .lock file and uses its existence to manage the lock.
    This is a blocking lock.
    """
    def __init__(self, lock_file_path, timeout=30):
        """
        Initializes the FileLock.
        Args:
            lock_file_path (str): The path to the lock file.
            timeout (int): Maximum time in seconds to wait for the lock.
        """
        self.lock_file_path = lock_file_path
        self.timeout = timeout
        self._process_thread_id = f"{os.getpid()}-{threading.get_ident()}"

    def acquire(self, delay=0.1):
        """
        Acquires the lock, waiting until it's free.
        Args:
            delay (float): Time in seconds to wait between checks.
        Returns:
            bool: True if the lock was acquired, False if it timed out.
        """
        start_time = time.time()
        while True:
            try:
                # Attempt to create the file in exclusive mode
                with open(self.lock_file_path, 'x') as f:
                    f.write(self._process_thread_id)
                return True
            except FileExistsError:
                if time.time() - start_time > self.timeout:
                    return False
                time.sleep(delay)

    def release(self):
        """
        Releases the lock by deleting the lock file.
        It checks if the lock is held by the current process/thread before releasing.
        """
        try:
            # Verify that the current process/thread owns the lock
            with open(self.lock_file_path, 'r') as f:
                owner_id = f.read()
            
            if owner_id == self._process_thread_id:
                os.remove(self.lock_file_path)
            else:
                # Another process/thread holds the lock, do not release it
                pass
        except FileNotFoundError:
            # Lock was already released
            pass
        except Exception:
            # Handle other potential errors, like permission issues
            pass

    def __enter__(self):
        """
        Context manager entry. Acquires the lock.
        """
        if not self.acquire():
            raise TimeoutError(f"Could not acquire lock for {self.lock_file_path}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Context manager exit. Releases the lock.
        """
        self.release()
