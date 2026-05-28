import sys
import os

# Add src to python path so we can import gui
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# The imports will work because we added 'src' to sys.path above
from main import main

if __name__ == "__main__":
    main()
