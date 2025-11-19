import os
from pathlib import Path

# --- 1. Project Configuration ---
# PROJECT_NAME is no longer used for directory creation, but kept for printing
PROJECT_NAME = "enterprise-knowledge-agent"

# Define the structure starting with the immediate sub-folders and files
STRUCTURE = {
    '__files__': [  # Files to be created in the current directory (the project root)
        ".gitignore",
        "README.md",
        "pyproject.toml",
        ".env.example",
    ],

    "frontend": {
        '__files__': [
            "README.md"
        ]
    },

    "backend": {
        '__files__': [
            "main.py",
            "config.py",
        ],

        "api": {
            '__files__': [
                "__init__.py",
                "chat_router.py",
            ],
        },

        "core": {
            '__files__': [
                "__init__.py",
                "agent_state.py",
                "graph_builder.py",
                "nodes.py",
            ],
        },

        "tools": {
            '__files__': [
                "__init__.py",
                "hr_tools.py",
                "finance_tools.py",
            ],
        },

        "services": {
            '__files__': [
                "__init__.py",
                "vector_store.py",
                "data_ingestion.py",
            ],
        },
    },

    "tests": {
        '__files__': [
            "__init__.py",
        ],
        "unit": {
            '__files__': [
                "__init__.py",
                "test_tools.py",
            ],
        },
        "integration": {
            '__files__': [
                "__init__.py",
                "test_graph.py",
            ],
        },
    },
}


# --- 2. Helper Functions (Unchanged) ---

def create_files_and_directories(base_path, structure):
    """Recursively creates directories and initializes files based on the new structure."""
    path = Path(base_path)

    for name, content in structure.items():
        if name == '__files__':
            # Handle file creation for the current directory
            for file_name in content:
                file_path = path / file_name
                file_path.touch(exist_ok=True)
                print(f"  - Initialized file: {file_path}")
            continue

        # It must be a directory
        current_path = path / name
        os.makedirs(current_path, exist_ok=True)
        print(f"Created directory: {current_path}")

        # Recurse into the directory content
        if isinstance(content, dict):
            create_files_and_directories(current_path, content)


# --- 3. Main Execution (Direct Execution) ---

if __name__ == "__main__":
    print(f"Starting project scaffolding for sub-directories in '{os.getcwd().split(os.sep)[-1]}'...")

    # Start the recursion from the current directory (Path(".")) using the updated STRUCTURE
    create_files_and_directories(Path("."), STRUCTURE)

    print("\nProject structure initialized successfully!")
    print("Next Steps:")
    print("1. Fill in the contents of 'pyproject.toml' and '.env.example'.")
    print("2. Run 'cd frontend && npm create react-app . --template typescript' to set up the React project.")
    print("3. Install Python dependencies using your chosen tool (e.g., 'poetry install').")