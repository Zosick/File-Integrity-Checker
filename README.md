# File Integrity Checker

A simple but powerful tool for verifying file integrity by checking file hashes (MD5, SHA-1, SHA-256, etc.).

This tool allows you to verify that a downloaded file is genuine and has not been corrupted or tampered with. You can provide the file and its official hash, and the tool will tell you if they match.

## Features

- **Interactive Mode**: A user-friendly, step-by-step guide to verifying a file.
- **CLI Mode**: For quick checks directly from the command line.
- **Multiple Hash Algorithms**: Automatically detects and supports a wide range of hash algorithms available on your system (MD5, SHA1, SHA256, SHA512, and more).
- **Hash File Support**: Can parse hashes from text files.
- **Build Script**: Comes with a full-featured build script to create a standalone executable.
- **Code Signing**: The build script supports code signing for Windows executables.

## Building the Application

To build the standalone executable, you need to have Python installed and the required packages.

1.  **Install Dependencies**:

    ```bash
    pip install -r requirements.txt
    ```

2.  **Run the Build Script**:

    ```bash
    python build.py
    ```

    The executable will be created in the `dist/` directory.

## Usage

### Interactive Mode

To run the application in interactive mode, simply run the executable or the main script without any arguments:

```bash
python src/main.py
```

The application will guide you through the process of providing the hash and the file to verify.

### Command-Line Interface (CLI) Mode

For quick verification, you can use the CLI mode. Provide the file to check as the first argument and the hash (or a file containing the hash) as the second argument.

**Syntax**:

```bash
python src/main.py <file_to_check> <hash_or_hash_file>
```

**Example**:

```bash
python src/main.py "C:\Users\Downloads\ubuntu.iso" "d41d8cd98f00b204e9800998ecf8427e"
```

## Code Signing

The build script supports signing the Windows executable with a `.pfx` certificate. To use this feature:

1.  Place your `.pfx` file in the project's root directory.
2.  Run the build script. It will automatically detect the `.pfx` file and prompt for a password.

**Security Note**: You can provide the password with the `-p` argument (`python build.py -p your_password`). Be aware that this may save your password in your shell history.

## Attributions

The application icon (`favicon.ico`) was downloaded from [Magnific](https://magnific.com/) stock images.