# Project Structure

```
File_Integrity_Checker/
├── .gitignore
├── build.py
├── README.md
├── requirements.txt
├── assets/
│   └── hash.ico
├── docs/
│   ├── project_structure.md
│   └── workflow_diagram.txt
├── src/
│   ├── __init__.py
│   ├── hash_utils.py
│   └── main.py
└── tests/
    ├── __init__.py
    ├── test_hash_utils.py
    └── test_main.py
```

## File Descriptions

- **.gitignore**: Specifies intentionally untracked files to ignore.
- **build.py**: The build script for creating the executable using PyInstaller.
- **README.md**: The main documentation file for the project.
- **requirements.txt**: A file listing the Python packages required by the project.
- **assets/hash.ico**: The icon file for the executable.
- **docs/**: Contains documentation files.
  - **project_structure.md**: This file, describing the project structure.
  - **workflow_diagram.txt**: A text-based diagram of the application's workflow.
- **src/**: Contains the source code for the application.
  - **__init__.py**: Makes the `src` directory a Python package.
  - **hash_utils.py**: Core logic for hashing files.
  - **main.py**: The main entry point of the application, containing the UI logic.
- **tests/**: Contains the tests for the application.
  - **__init__.py**: Makes the `tests` directory a Python package.
  - **test_hash_utils.py**: Unit tests for `hash_utils.py`.
  - **test_main.py**: Unit tests for `main.py`.
