#!/usr/bin/env python3
import sys
import os
import subprocess
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt
import shutil
import argparse
import getpass
import hashlib
from datetime import datetime

console = Console()

MAIN_SCRIPT = "src/main.py"
EXE_NAME = "File Integrity Checker.exe"
ICON_FILE = "assets/hash.ico"

DIST_PATH = Path("dist")
BUILD_PATH = Path("build")
EXE_PATH = DIST_PATH / EXE_NAME


def clean_build_artifacts():
    console.print("🧹 Cleaning previous build artifacts...")
    try:
        if DIST_PATH.exists():
            shutil.rmtree(DIST_PATH)
        if BUILD_PATH.exists():
            shutil.rmtree(BUILD_PATH)
        for f in Path(".").glob("*.spec"):
            f.unlink()
        console.print("[green]✓ Cleanup complete.[/green]")
    except Exception as e:
        console.print(f"[yellow]⚠ Could not clean everything: {e}[/yellow]")


def run_build():
    console.rule("📦 Building File Integrity Checker", style="bold cyan")
    clean_build_artifacts()

    if not Path(MAIN_SCRIPT).exists():
        console.print(f"[red]✗ Entry script '{MAIN_SCRIPT}' not found.[/red]")
        return False

    args = []

    if Path(ICON_FILE).exists():
        console.print("   [green]✓ Icon found[/green]")
        args.append(f"--icon={ICON_FILE}")
    else:
        console.print("[yellow]⚠ No icon found — using default[/yellow]")

    args.extend(
        [
            "--onefile",
            "--windowed",
            "--paths=src",
            "--add-data=assets;assets",
            f"--name={EXE_NAME.replace('.exe','')}",
            "--clean",
            "--noconfirm",
            MAIN_SCRIPT,
        ]
    )

    cmd = [sys.executable, "-m", "PyInstaller"] + args
    console.print(f"\nRunning PyInstaller...\n")

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True,
        ) as progress:
            task = progress.add_task(f"Building {EXE_NAME}...", total=None)
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            progress.update(
                task, completed=True, description="[green]✓ Build complete[/green]"
            )

        if not EXE_PATH.exists():
            console.print(f"[red]✗ Build finished but EXE missing at {EXE_PATH}[/red]")
            console.print(Panel(result.stdout, title="PyInstaller Output"))
            return False

        console.print(f"[bold green]✅ Built successfully: {EXE_PATH}[/bold green]")
        return True

    except subprocess.CalledProcessError as e:
        console.print("[red]✗ PyInstaller failed[/red]")
        console.print(Panel(e.stdout + "\n---\n" + e.stderr, border_style="red"))
        return False


def find_signtool() -> Path | None:
    if "ProgramFiles(x86)" not in os.environ:
        return None
    base = Path(os.environ["ProgramFiles(x86)"]) / "Windows Kits" / "10" / "bin"
    if not base.exists():
        return None
    paths = list(base.rglob("signtool.exe"))
    if not paths:
        return None
    return next((p for p in paths if "x64" in str(p).lower()), paths[0])


def run_signing(exe_path, cli_password=None):
    console.rule("🔐 Code Signing", style="bold yellow")

    pfx = list(Path(".").rglob("*.pfx"))
    if not pfx:
        console.print("[yellow]⚠ No .pfx found — skipping signing[/yellow]")
        return True
    if len(pfx) > 1:
        console.print("[red]✗ Multiple .pfx certificates detected[/red]")
        return False

    pfx = pfx[0]
    signtool = find_signtool()
    if not signtool:
        console.print("[yellow]⚠ signtool.exe not found — skipping signing[/yellow]")
        return True

    console.print(f"   [green]✓ Using certificate:[/green] {pfx}")
    console.print(f"   [green]✓ Using signtool:[/green] {signtool}")

    password = cli_password or getpass.getpass("Enter PFX password: ")

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as p:
            t = p.add_task("Signing...", total=1)
            subprocess.run(
                [
                    str(signtool),
                    "sign",
                    "/f",
                    str(pfx),
                    "/p",
                    password,
                    "/fd",
                    "sha256",
                    "/tr",
                    "http://timestamp.digicert.com",
                    "/td",
                    "sha256",
                    str(exe_path),
                ],
                check=True,
                capture_output=True,
            )
            p.update(t, completed=True, description="[green]✓ Signed[/green]")

        subprocess.run(
            [str(signtool), "verify", "/pa", "/v", str(exe_path)],
            check=True,
            capture_output=True,
        )

        console.print("[bold green]✅ Signature verified[/bold green]")
        return True

    except Exception as e:
        console.print(f"[red]✗ Signing failed: {e}[/red]")
        return False


def generate_and_save_hashes(exe_path):
    console.rule("🧮 Generating Hashes", style="bold blue")
    algorithms = {
        "SHA-256": hashlib.sha256,
        "SHA-512": hashlib.sha512,
        "SHA3-256": hashlib.sha3_256,
        "SHA3-512": hashlib.sha3_512,
    }

    hashers = {name: algo() for name, algo in algorithms.items()}
    with open(exe_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            for hasher in hashers.values():
                hasher.update(chunk)
                
    results = {name: hasher.hexdigest() for name, hasher in hashers.items()}

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")

    with open(DIST_PATH / f"hashes_{ts}.txt", "w") as f:
        f.write(f"File: {EXE_NAME}\nGenerated: {datetime.now()}\n\n")
        for k, v in results.items():
            f.write(f"{k}: {v}\n")

    sha256 = results["SHA-256"]

    with open(DIST_PATH / "hash.txt", "w") as f:
        f.write(f"SHA-256: {sha256}\n")

    with open(DIST_PATH / f"{EXE_NAME}.sha256", "w") as f:
        f.write(f"{sha256}  {EXE_NAME}\n")

    console.print("[green]✅ hash.txt written")
    console.print("[green]✅ .sha256 created")
    console.print("[green]✅ developer log saved")


def main():
    parser = argparse.ArgumentParser(
        description="Build + sign + hash File Integrity Checker"
    )
    parser.add_argument("-p", "--password", help="Certificate password")
    args = parser.parse_args()

    console.clear()
    console.rule("🚀 File Integrity Checker Build Pipeline", style="bold cyan")

    if not run_build():
        return 1

    can_sign = any(Path(".").rglob("*.pfx")) and find_signtool()
    should_sign = False

    if args.password:
        should_sign = True
    elif can_sign:
        should_sign = (
            Prompt.ask("Sign the executable?", choices=["y", "n"], default="y") == "y"
        )

    if should_sign:
        if not run_signing(EXE_PATH, cli_password=args.password):
            console.print("[red]✗ Build failed during signing step.[/red]")
            return 1

    generate_and_save_hashes(EXE_PATH)

    console.rule("✅ Build Complete", style="bold green")
    return 0


if __name__ == "__main__":
    sys.exit(main())

