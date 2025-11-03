from flask import Flask, request, jsonify, send_from_directory
import sys
import os

# Add the tax_tool directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from tax_tool.services.pdf_parser import W2PDFParser

app = Flask(__name__)

@app.route('/')
def calculator():
    with open('tax_calculator_pro_fixed.html', 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/api/parse_w2_pdf', methods=['POST'])
def parse_w2_pdf():
    """API endpoint for parsing W-2 PDF files using the professional parser"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'File must be a PDF'}), 400
        
        # Use the professional W2PDFParser
        parser = W2PDFParser()
        
        # Parse the PDF
        file_content = file.read()
        parsed_data = parser.parse(file_content)
        
        # Convert to format expected by the calculator
        w2_data = []
        if parsed_data.get('wages', 0) > 0:
            w2_record = {
                'employer': parsed_data.get('employer_name', 'Extracted from PDF'),
                'wages': float(parsed_data.get('wages', 0)),
                'withheld': float(parsed_data.get('federal_income_tax_withheld', 0)),
                'ss': float(parsed_data.get('social_security_tax_withheld', 0)),
                'medi': float(parsed_data.get('medicare_tax_withheld', 0))
            }
            w2_data.append(w2_record)
        
        return jsonify({
            'success': True,
            'w2_data': w2_data,
            'parsed_fields': parsed_data,
            'pages': parsed_data.get('pages', 1)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/debug')
def debug():
    return '''<!DOCTYPE html>
<html><head><title>Tax Calculator Pro - Professional PDF Parser</title></head>
<body style="font-family: Arial; padding: 20px; background: #f0f0f0;">
<h1>🏆 Tax Calculator Pro - Professional PDF Parser</h1>
<div style="background: white; padding: 20px; border-radius: 10px; margin: 20px 0;">
<h2>🆕 UPGRADED: Professional W-2 PDF Parser</h2>
<ul>
<li><strong>🎯 PDFPlumber Engine</strong> - Industry-standard PDF text extraction</li>
<li><strong>📊 Precise Pattern Matching</strong> - W-2 specific regex patterns</li>
<li><strong>🏢 Complete Field Recognition</strong> - All standard W-2 boxes</li>
<li><strong>✅ High Accuracy</strong> - Designed specifically for tax forms</li>
<li><strong>🔧 Server-Side Processing</strong> - More reliable than client-side OCR</li>
</ul>
</div>
<div style="background: linear-gradient(135deg, #e17055, #d63031); color: white; padding: 15px; border-radius: 10px;">
<h3>🚀 Improvements Over Generic OCR:</h3>
<ul>
<li><strong>Field-Specific Patterns:</strong> Knows exactly where W-2 data appears</li>
<li><strong>Better Text Extraction:</strong> PDFPlumber vs generic OCR</li>
<li><strong>Employer Identification:</strong> Proper company name extraction</li>
<li><strong>All Tax Boxes:</strong> Wages, withholding, SS, Medicare, state taxes</li>
<li><strong>Error Handling:</strong> Professional validation and fallbacks</li>
</ul>
</div>
<div style="background: linear-gradient(135deg, #00b894, #00a085); color: white; padding: 15px; border-radius: 10px; margin-top: 20px;">
<h3>🌐 Access Professional Parser:</h3>
<p><strong>Main Interface:</strong> <a href="/" style="color: white;">http://localhost:8088/</a></p>
<p><strong>API Endpoint:</strong> POST to /api/parse_w2_pdf</p>
</div>
<div style="background: #ddd; padding: 15px; border-radius: 10px; margin-top: 20px;">
<h3>📋 Supported W-2 Fields:</h3>
<ul>
<li><strong>Employer Info:</strong> Name, EIN</li>
<li><strong>Employee SSN:</strong> Social Security Number</li>
<li><strong>Box 1:</strong> Wages, tips, other compensation</li>
<li><strong>Box 2:</strong> Federal income tax withheld</li>
<li><strong>Box 3:</strong> Social security wages</li>
<li><strong>Box 4:</strong> Social security tax withheld</li>
<li><strong>Box 5:</strong> Medicare wages and tips</li>
<li><strong>Box 6:</strong> Medicare tax withheld</li>
<li><strong>State Data:</strong> State wages and income tax</li>
</ul>
</div>
</body></html>'''

@app.route('/deductions')
def deduction_summaries():
    return send_from_directory('.', 'deduction_summaries.html')

if __name__ == '__main__':
    print('🏆 TAX CALCULATOR PRO - PROFESSIONAL PDF PARSER')
    print('🎯 PDFPlumber-powered W-2 extraction')
    print('📊 Precision-engineered for tax documents')
    print('✅ High accuracy field-specific parsing')
    print('🌐 Server: http://localhost:8088/')
    print('📋 Deduction Summaries: http://localhost:8088/deductions')
    app.run(host='0.0.0.0', port=8088, debug=False)