from flask import Flask

app = Flask(__name__)

@app.route('/')
def calculator():
    with open('tax_calculator.html', 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/debug')
def debug():
    return '''<!DOCTYPE html>
<html><head><title>System Status</title></head>
<body style="font-family: Arial; padding: 20px; background: #f0f0f0;">
<h1>🎯 Tax Calculator - Phase C Edition with Client Management</h1>
<div style="background: white; padding: 20px; border-radius: 10px; margin: 20px 0;">
<h2>✅ New Features Added:</h2>
<ul>
<li><strong>👤 Client Management System</strong> - Create, save, load client data</li>
<li><strong>📂 Data Persistence</strong> - LocalStorage client file management</li>  
<li><strong>📋 Export Functionality</strong> - Download client packages</li>
<li><strong>🏆 Enhanced Phase C Display</strong> - Improved styling and visibility</li>
<li><strong>💾 Auto-Save Capability</strong> - Preserve client work sessions</li>
</ul>
</div>
<div style="background: linear-gradient(135deg, #74b9ff, #0984e3); color: white; padding: 15px; border-radius: 10px;">
<h3>🚀 Access Points:</h3>
<p><strong>Main Calculator:</strong> <a href="/" style="color: white;">http://localhost:8085/</a></p>
<p><strong>Client Management:</strong> Available in header of main interface</p>
</div>
</body></html>'''

if __name__ == '__main__':
    print('🎯 TAX CALCULATOR - PHASE C + CLIENT MANAGEMENT')
    print('📂 Client file management system active')
    print('🏆 Phase C Advanced scenarios enhanced') 
    print('💾 Data persistence and export features')
    print('🌐 Server: http://localhost:8085/')
    app.run(host='0.0.0.0', port=8085, debug=False)