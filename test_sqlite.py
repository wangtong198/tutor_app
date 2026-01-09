from langgraph.checkpoint.sqlite import SqliteSaver
from src.config import Config
import sys

try:
    print(f"Testing SqliteSaver with path: {Config.SQLITE_DB_PATH}")
    with SqliteSaver.from_conn_string(Config.SQLITE_DB_PATH) as cp:
        print(f"Checkpointer type: {type(cp)}")
        if hasattr(cp, 'get_next_version'):
            print("✓ Checkpointer has get_next_version")
        else:
            print("✗ Checkpointer DOES NOT have get_next_version")
            print(f"Attributes: {dir(cp)}")
except Exception as e:
    print(f"Error during test: {type(e).__name__}: {e}")

