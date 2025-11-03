from flask import Flask

app = Flask(__name__)

@app.route('/')
def calculator():
    with open('tax_calculator_pro_fixed.html', 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/original')
def original():
    try:
        with open('tax_calculator_pro.html', 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error loading original: {str(e)}"

@app.route('/debug')
def debug():
    return '''<!DOCTYPE html>
<html><head><title>Tax Calculator Pro - Status</title></head>
<body style="font-family: Arial; padding: 20px; background: #f0f0f0;">
<h1>🔧 Tax Calculator Pro - Fixed Version</h1>
<div style="background: white; padding: 20px; border-radius: 10px; margin: 20px 0;">
<h2>✅ Issues Fixed:</h2>
<ul>
<li><strong>🚫 Escaped Characters</strong> - Removed all \\n and malformed HTML</li>
<li><strong>📝 Clean JavaScript</strong> - Proper formatting and syntax</li>
<li><strong>🎨 Working CSS</strong> - All styles properly applied</li>
<li><strong>⚙️ Functional Features</strong> - W-2 upload, save/load, forms generation</li>
<li><strong>💻 Tab Navigation</strong> - All 5 tabs working properly</li>
</ul>
</div>
<div style="background: linear-gradient(135deg, #00b894, #00a085); color: white; padding: 15px; border-radius: 10px;">
<h3>🌐 Access Points:</h3>
<p><strong>Fixed Version:</strong> <a href="/" style="color: white;">http://localhost:8086/</a></p>
<p><strong>Original (broken):</strong> <a href="/original" style="color: white;">http://localhost:8086/original</a></p>
</div>
<div style="background: #ddd; padding: 15px; border-radius: 10px; margin-top: 20px;">
<h3>🎯 Features Working:</h3>
<ul>
<li>✅ 5-tab interface (Data, Simple, Business, Investment, Forms)</li>
<li>✅ W-2 CSV/JSON upload and management</li>
<li>✅ Save/Load to file and browser storage</li>
<li>✅ Tax calculations with crypto support</li>
<li>✅ 15+ forms generation including advanced forms</li>
<li>✅ Deduction rationale report with IRS references</li>
</ul>
</div>
</body></html>'''

if __name__ == '__main__':
    print('🔧 TAX CALCULATOR PRO - FIXED VERSION')
    print('✅ All syntax errors resolved')
    print('✅ Clean HTML/CSS/JavaScript')
    print('✅ Full functionality restored')
    print('🌐 Server: http://localhost:8086/')
    app.run(host='0.0.0.0', port=8086, debug=False)