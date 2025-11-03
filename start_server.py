#!/usr/bin/env python3
"""
Local Tax API Server Launcher
Simple script to start the Flask server for local testing
"""
import webbrowser
import time
import threading
from tax_api_server import app

def open_browser():
    """Open browser to the calculator after server starts"""
    time.sleep(2)  # Wait for server to start
    webbrowser.open('http://localhost:5000')
    webbrowser.open('file://' + __file__.replace('start_server.py', 'tax_calculator.html'))

if __name__ == '__main__':
    print("🚀 Starting Tax Deduction API Server...")
    print("📊 API will be available at: http://localhost:5000")
    print("🧮 Calculator will open in your browser")
    print("Press Ctrl+C to stop the server")
    print("-" * 50)
    
    # Start browser in separate thread
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    # Start Flask server
    app.run(host='localhost', port=5000, debug=True)