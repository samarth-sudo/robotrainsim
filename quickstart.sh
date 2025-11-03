#!/bin/bash

# Lovable RoboForge - Quick Start Script
# Automates initial setup

set -e  # Exit on error

echo "🤖 Lovable RoboForge - Quick Start"
echo "=================================="
echo ""

# Check Python version
echo "📝 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   Found: Python $python_version"

if ! python3 -c 'import sys; exit(0 if sys.version_info >= (3, 11) else 1)'; then
    echo "   ❌ Error: Python 3.11+ required"
    exit 1
fi
echo "   ✅ Python version OK"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "   ✅ Virtual environment created"
else
    echo "📦 Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate
echo "   ✅ Activated"
echo ""

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip --quiet
echo "   ✅ Pip upgraded"
echo ""

# Install dependencies
echo "📥 Installing dependencies (this may take a few minutes)..."
pip install -r requirements.txt --quiet
echo "   ✅ Dependencies installed"
echo ""

# Check if Modal is authenticated
echo "🔐 Checking Modal authentication..."
if modal token verify &>/dev/null; then
    echo "   ✅ Modal authenticated"
else
    echo "   ⚠️  Modal not authenticated"
    echo "   Run: modal setup"
    echo ""
    read -p "   Do you want to setup Modal now? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        modal setup
    fi
fi
echo ""

# Check for .env file
echo "🔑 Checking API keys..."
if [ ! -f ".env" ]; then
    echo "   ⚠️  .env file not found"
    echo "   Creating from template..."
    cp .env.example .env
    echo "   ✅ Created .env file"
    echo ""
    echo "   ⚠️  IMPORTANT: Edit .env and add your API keys!"
    echo "   You need either OpenAI or Anthropic API key"
    echo ""
else
    echo "   ✅ .env file exists"
fi
echo ""

# Deploy to Modal
echo "🚀 Deploying to Modal..."
read -p "   Deploy Modal app now? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    modal deploy modal_app.py
    echo "   ✅ Deployed to Modal"
else
    echo "   ⏭️  Skipped deployment"
    echo "   Run later with: modal deploy modal_app.py"
fi
echo ""

# Summary
echo "=================================="
echo "✅ Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Edit .env and add your API keys (OpenAI or Anthropic)"
echo ""
echo "2. Create Modal secrets:"
echo "   modal secret create openai-secret OPENAI_API_KEY=your_key"
echo ""
echo "3. If you haven't deployed yet:"
echo "   modal deploy modal_app.py"
echo ""
echo "4. Start the app:"
echo "   streamlit run app.py"
echo ""
echo "5. Open browser: http://localhost:8501"
echo ""
echo "📖 For detailed instructions, see: SETUP_GUIDE.md"
echo ""
echo "🤖 Happy robot training!"
echo ""
