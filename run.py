#!/usr/bin/env python3
"""
Cross-platform runner script for BOGO Finder
Handles virtual environment activation and running the app
"""
import os
import sys
import subprocess
import platform

def main():
    """Main runner function"""
    # Determine paths based on platform
    if platform.system() == "Windows":
        python_path = "venv\\Scripts\\python.exe"
        activate_script = "venv\\Scripts\\activate.bat"
    else:
        python_path = "venv/bin/python"
        activate_script = "venv/bin/activate"
    
    # Check if virtual environment exists
    if not os.path.exists(python_path):
        print("❌ Virtual environment not found!")
        print("🔧 Please run setup first:")
        print("   python setup.py")
        sys.exit(1)
    
    # Check if .env exists
    if not os.path.exists(".env"):
        print("⚠️  Warning: .env file not found!")
        print("📝 Creating from template...")
        if os.path.exists("env.example"):
            import shutil
            shutil.copy("env.example", ".env")
            print("✅ Created .env file")
            print("📝 Please edit .env with your API keys before running")
        else:
            print("❌ env.example not found!")
            sys.exit(1)
    
    # Run the application
    print("🚀 Starting BOGO Finder...")
    print("📍 API will be available at: http://localhost:8000")
    print("📖 API docs will be at: http://localhost:8000/docs")
    print("🛑 Press Ctrl+C to stop\n")
    
    try:
        # Run with the virtual environment Python
        subprocess.run([python_path, "main.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 BOGO Finder stopped")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error running application: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print(f"\n❌ Python not found at {python_path}")
        print("🔧 Please run setup first: python setup.py")
        sys.exit(1)

if __name__ == "__main__":
    main()
