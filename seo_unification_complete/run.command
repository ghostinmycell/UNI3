#!/bin/bash
# SEO Unification Engine - Main Runner
# Make this executable: chmod +x run.command
# Then double-click on Mac or run: ./run.command

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if venv exists
if [ ! -d "venv" ]; then
    clear
    echo "❌ Virtual environment not found!"
    echo ""
    echo "Please run install.command first"
    echo ""
    read -p "Press Enter to exit..."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

while true; do
    clear
    echo "=========================================="
    echo "   SEO UNIFICATION ENGINE v2.0"
    echo "=========================================="
    echo ""
    echo "Choose an option:"
    echo ""
    echo "1) 🌐 Start Web UI (http://localhost:5000)"
    echo "2) 📊 Batch Analysis (domains.txt)"
    echo "3) 🔍 Analyze Single Domain"
    echo "4) 📁 Open Output Folder"
    echo "5) ❓ View Documentation"
    echo "6) 🔄 Update/Reinstall"
    echo "7) ❌ Exit"
    echo ""
    read -p "Enter choice [1-7]: " choice
    
    case $choice in
        1)
            clear
            echo "=========================================="
            echo "  STARTING WEB UI"
            echo "=========================================="
            echo ""
            echo "🚀 Server starting..."
            echo "📍 Open your browser to: http://localhost:5000"
            echo ""
            echo "Press Ctrl+C to stop the server"
            echo ""
            python3 web_ui.py
            ;;
        2)
            clear
            echo "=========================================="
            echo "  BATCH ANALYSIS"
            echo "=========================================="
            echo ""
            
            # Check if domains.txt exists
            if [ ! -f "domains.txt" ]; then
                echo "❌ domains.txt not found!"
                echo ""
                echo "Creating sample domains.txt..."
                cat > domains.txt << 'DOMAINS'
# Add your domains here (one per line)
# Lines starting with # are comments

example.com
wikipedia.org

# Add more domains below:

DOMAINS
                echo "✅ Created domains.txt"
                echo ""
                echo "Please edit domains.txt and add your domains, then run again."
                read -p "Press Enter to continue..."
                continue
            fi
            
            echo "📝 Found domains.txt"
            echo ""
            read -p "Enter delay between requests (default 2.0 seconds): " delay
            delay=${delay:-2.0}
            
            echo ""
            echo "🚀 Starting batch analysis..."
            echo ""
            python3 batch_analyzer.py -i domains.txt -d "$delay"
            
            echo ""
            echo "=========================================="
            echo "✅ BATCH ANALYSIS COMPLETE"
            echo "=========================================="
            echo ""
            echo "Results saved to:"
            echo "  📊 output/batch_results.csv"
            echo "  📄 output/*.json"
            echo "  📈 output/summary.json"
            echo ""
            read -p "Press Enter to continue..."
            ;;
        3)
            clear
            echo "=========================================="
            echo "  SINGLE DOMAIN ANALYSIS"
            echo "=========================================="
            echo ""
            read -p "Enter domain (e.g., example.com): " domain
            
            if [ -z "$domain" ]; then
                echo "❌ No domain entered"
                read -p "Press Enter to continue..."
                continue
            fi
            
            echo ""
            echo "🚀 Analyzing $domain..."
            echo ""
            
            # Use the project's RUN.py if it exists, otherwise use batch analyzer
            if [ -f "/mnt/project/RUN.py" ]; then
                cd /mnt/project
                python3 RUN.py "$domain" -v
                cd "$SCRIPT_DIR"
            else
                python3 batch_analyzer.py -i <(echo "$domain")
            fi
            
            echo ""
            echo "✅ Analysis complete!"
            echo ""
            read -p "Press Enter to continue..."
            ;;
        4)
            # Open output folder
            if [ -d "output" ]; then
                if [[ "$OSTYPE" == "darwin"* ]]; then
                    open output
                elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
                    xdg-open output 2>/dev/null || nautilus output 2>/dev/null || echo "Please manually open: output/"
                fi
                echo "📁 Opening output folder..."
            else
                echo "❌ Output folder doesn't exist yet. Run an analysis first."
            fi
            sleep 2
            ;;
        5)
            clear
            if [ -f "COMPLETE_README.md" ]; then
                less COMPLETE_README.md
            else
                echo "📚 Documentation files:"
                echo ""
                ls -1 *.md 2>/dev/null || echo "No markdown files found"
                echo ""
                read -p "Press Enter to continue..."
            fi
            ;;
        6)
            clear
            echo "=========================================="
            echo "  UPDATE/REINSTALL"
            echo "=========================================="
            echo ""
            echo "This will reinstall all dependencies..."
            echo ""
            read -p "Continue? (y/n): " confirm
            
            if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
                ./install.command
            fi
            ;;
        7)
            clear
            echo "👋 Goodbye!"
            echo ""
            exit 0
            ;;
        *)
            echo ""
            echo "❌ Invalid choice!"
            sleep 2
            ;;
    esac
done
