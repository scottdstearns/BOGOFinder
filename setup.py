#!/usr/bin/env python3
"""
Cross-platform setup script for BOGO Finder
Works on both macOS and Windows
"""
import os
import sys
import subprocess
import platform

def run_command(command, check=True):
    """Run a command and handle errors"""
    print(f"Running: {command}")
    try:
        result = subprocess.run(command, shell=True, check=check, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {e}")
        if e.stderr:
            print(f"Error output: {e.stderr}")
        return False

def main():
    """Main setup function"""
    print("🚀 Setting up BOGO Finder...")
    print(f"Platform: {platform.system()} {platform.release()}")
    print(f"Python: {sys.version}")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        sys.exit(1)
    
    # Create virtual environment
    venv_name = "venv"
    if not os.path.exists(venv_name):
        print("📦 Creating virtual environment...")
        if not run_command(f"{sys.executable} -m venv {venv_name}"):
            print("❌ Failed to create virtual environment")
            sys.exit(1)
    else:
        print("✅ Virtual environment already exists")
    
    # Determine activation script based on platform
    if platform.system() == "Windows":
        activate_script = f"{venv_name}\\Scripts\\activate"
        pip_path = f"{venv_name}\\Scripts\\pip"
        python_path = f"{venv_name}\\Scripts\\python"
    else:
        activate_script = f"{venv_name}/bin/activate"
        pip_path = f"{venv_name}/bin/pip"
        python_path = f"{venv_name}/bin/python"
    
    # Upgrade pip
    print("📦 Upgrading pip...")
    if not run_command(f"{python_path} -m pip install --upgrade pip"):
        print("⚠️ Warning: Failed to upgrade pip")
    
    # Install requirements
    print("📦 Installing Python dependencies...")
    if not run_command(f"{pip_path} install -r requirements.txt"):
        print("❌ Failed to install requirements")
        sys.exit(1)
    
    # Create .env file if it doesn't exist
    if not os.path.exists(".env"):
        print("📝 Creating .env file...")
        with open(".env", "w") as f:
            with open("env.example", "r") as example:
                f.write(example.read())
        print("✅ Created .env file from template")
        print("📝 Please edit .env file with your actual API keys")
    
    print("\n🎉 Setup complete!")
    print("\n📋 Next steps:")
    print("1. Edit .env file with your API keys (SendGrid, Twilio)")
    print("2. Activate virtual environment:")
    if platform.system() == "Windows":
        print(f"   .\\{venv_name}\\Scripts\\activate")
    else:
        print(f"   source {venv_name}/bin/activate")
    print("3. Run the application:")
    print("   python main.py")
    print("4. Open browser to http://localhost:8000")
    print("\n📖 See README.md for more details")

if __name__ == "__main__":
    main()
