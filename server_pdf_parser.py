from flask import Flask

app = Flask(__name__)

@app.route('/')
def calculator():
    with open('tax_calculator_pro_fixed.html', 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/debug')
def debug():
    return '''<!DOCTYPE html>
<html><head><title>Tax Calculator Pro - PDF Parser</title></head>
<body style="font-family: Arial; padding: 20px; background: #f0f0f0;">
<h1>📄 Tax Calculator Pro - PDF Parser Edition</h1>
<div style="background: white; padding: 20px; border-radius: 10px; margin: 20px 0;">
<h2>🆕 NEW: PDF W-2 Processing</h2>
<ul>
<li><strong>📄 PDF Upload</strong> - Direct W-2 PDF file processing</li>
<li><strong>🔍 OCR Technology</strong> - Tesseract.js for text extraction</li>
<li><strong>📊 Smart Parsing</strong> - Automatic W-2 data recognition</li>
<li><strong>🎯 Box Matching</strong> - Identifies wages, withholding, SS, Medicare</li>
<li><strong>✅ Multiple Formats</strong> - CSV, JSON, and PDF support</li>
</ul>
</div>
<div style="background: linear-gradient(135deg, #6c5ce7, #a29bfe); color: white; padding: 15px; border-radius: 10px;">
<h3>🔧 Technical Features:</h3>
<ul>
<li><strong>PDF.js Integration:</strong> Client-side PDF parsing</li>
<li><strong>Tesseract OCR:</strong> Advanced text recognition</li>
<li><strong>Smart Pattern Matching:</strong> Recognizes W-2 field layouts</li>
<li><strong>Error Handling:</strong> Graceful fallback options</li>
<li><strong>Progress Tracking:</strong> Real-time processing feedback</li>
</ul>
</div>
<div style="background: linear-gradient(135deg, #00b894, #00a085); color: white; padding: 15px; border-radius: 10px; margin-top: 20px;">
<h3>🌐 Access PDF-Enabled Calculator:</h3>
<p><strong>Main Interface:</strong> <a href="/" style="color: white;">http://localhost:8087/</a></p>
<p><strong>Test with PDFs:</strong> Upload W-2 PDF files in the Data & Files tab</p>
</div>
<div style="background: #ddd; padding: 15px; border-radius: 10px; margin-top: 20px;">
<h3>📋 How to Use PDF W-2 Parser:</h3>
<ol>
<li>Go to <strong>Data & Files</strong> tab</li>
<li>Click <strong>📄 Upload PDF W‑2</strong> button</li>
<li>Select your W-2 PDF file</li>
<li>Watch automatic processing and OCR extraction</li>
<li>Review extracted data in the W-2 table</li>
<li>Continue with tax calculations</li>
</ol>
</div>
</body></html>'''

if __name__ == '__main__':
    print('📄 TAX CALCULATOR PRO - PDF PARSER EDITION')
    print('🔍 OCR-powered W-2 extraction from PDF files')
    print('📊 Smart pattern matching for tax document data')
    print('✅ CSV, JSON, and PDF support')
    print('🌐 Server: http://localhost:8087/')
    app.run(host='0.0.0.0', port=8087, debug=False)