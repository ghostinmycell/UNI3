#!/usr/bin/env python3
"""
SEO Unification Engine - WEB UI
Simple localhost interface for analysis
"""
import sys
import json
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file

# Add project to path
sys.path.insert(0, '/mnt/project')

from seo_engine.core.fetcher import fetch_html, FetchError
from seo_engine.modules.analyzer import analyze_domain
from seo_engine.utils.url import normalize_url, extract_domain

# Import modules to register them
import seo_engine.modules.ninja
import seo_engine.modules.greyguru
import seo_engine.modules.competitive

app = Flask(__name__)
app.config['OUTPUT_DIR'] = Path('output')
app.config['OUTPUT_DIR'].mkdir(exist_ok=True)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SEO Unification Engine</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        .header {
            text-align: center;
            color: white;
            margin-bottom: 40px;
        }
        
        .header h1 {
            font-size: 3em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .header p {
            font-size: 1.2em;
            opacity: 0.9;
        }
        
        .card {
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            margin-bottom: 20px;
        }
        
        .input-group {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }
        
        input[type="text"] {
            flex: 1;
            padding: 15px 20px;
            font-size: 16px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            outline: none;
            transition: border-color 0.3s;
        }
        
        input[type="text"]:focus {
            border-color: #667eea;
        }
        
        button {
            padding: 15px 40px;
            font-size: 16px;
            font-weight: bold;
            color: white;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border: none;
            border-radius: 10px;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        
        button:active {
            transform: translateY(0);
        }
        
        button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none;
        }
        
        .loading {
            display: none;
            text-align: center;
            padding: 40px;
            color: #667eea;
        }
        
        .loading.active {
            display: block;
        }
        
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
            margin: 0 auto 20px;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .results {
            display: none;
        }
        
        .results.active {
            display: block;
        }
        
        .metric-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        
        .metric-box {
            padding: 20px;
            background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
            border-radius: 10px;
            border-left: 4px solid #667eea;
        }
        
        .metric-box h3 {
            font-size: 0.9em;
            color: #666;
            margin-bottom: 5px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .metric-box .value {
            font-size: 2em;
            font-weight: bold;
            color: #333;
        }
        
        .metric-box .label {
            font-size: 0.85em;
            color: #999;
            margin-top: 5px;
        }
        
        .section {
            margin: 30px 0;
        }
        
        .section h2 {
            color: #333;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }
        
        .tag {
            display: inline-block;
            padding: 5px 15px;
            background: #667eea;
            color: white;
            border-radius: 20px;
            margin: 5px;
            font-size: 0.9em;
        }
        
        .opportunity {
            padding: 15px;
            margin: 10px 0;
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            border-radius: 5px;
        }
        
        .opportunity.high {
            background: #f8d7da;
            border-left-color: #dc3545;
        }
        
        .opportunity.medium {
            background: #fff3cd;
            border-left-color: #ffc107;
        }
        
        .opportunity.low {
            background: #d1ecf1;
            border-left-color: #17a2b8;
        }
        
        .download-btn {
            display: inline-block;
            margin: 10px 5px;
            padding: 10px 20px;
            background: #28a745;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            font-size: 0.9em;
        }
        
        .download-btn:hover {
            background: #218838;
        }
        
        .error {
            background: #f8d7da;
            color: #721c24;
            padding: 15px;
            border-radius: 10px;
            border-left: 4px solid #dc3545;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 SEO Unification Engine</h1>
            <p>Ninja + GreyGuru + Competitive Intelligence</p>
        </div>
        
        <div class="card">
            <div class="input-group">
                <input 
                    type="text" 
                    id="domain" 
                    placeholder="Enter domain (e.g., example.com or https://example.com)"
                    onkeypress="if(event.key==='Enter') analyze()"
                >
                <button onclick="analyze()" id="analyzeBtn">Analyze</button>
            </div>
            
            <div class="loading" id="loading">
                <div class="spinner"></div>
                <p>Analyzing domain... This may take 10-30 seconds</p>
            </div>
            
            <div class="results" id="results"></div>
        </div>
    </div>
    
    <script>
        let currentResult = null;
        
        async function analyze() {
            const domain = document.getElementById('domain').value.trim();
            if (!domain) {
                alert('Please enter a domain');
                return;
            }
            
            const loadingEl = document.getElementById('loading');
            const resultsEl = document.getElementById('results');
            const btn = document.getElementById('analyzeBtn');
            
            // Show loading
            loadingEl.classList.add('active');
            resultsEl.classList.remove('active');
            btn.disabled = true;
            
            try {
                const response = await fetch('/api/analyze', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({domain: domain})
                });
                
                const data = await response.json();
                
                if (data.error) {
                    resultsEl.innerHTML = `<div class="error">${data.error}</div>`;
                } else {
                    currentResult = data;
                    displayResults(data);
                }
                
                resultsEl.classList.add('active');
                
            } catch (error) {
                resultsEl.innerHTML = `<div class="error">Error: ${error.message}</div>`;
                resultsEl.classList.add('active');
            } finally {
                loadingEl.classList.remove('active');
                btn.disabled = false;
            }
        }
        
        function displayResults(data) {
            const core = data.core || {};
            const ninja = data.ninja || {};
            const greyguru = data.greyguru || {};
            const competitive = data.competitive || {};
            
            const authority = greyguru.authority || {};
            const tech = greyguru.tech_stack || {};
            const opportunities = competitive.opportunities || [];
            
            let html = `
                <h2>Analysis Results for ${data.domain}</h2>
                
                <div class="metric-grid">
                    <div class="metric-box">
                        <h3>Local DR</h3>
                        <div class="value">${authority.local_dr || 0}</div>
                        <div class="label">Domain Rating Estimate</div>
                    </div>
                    <div class="metric-box">
                        <h3>Word Count</h3>
                        <div class="value">${core.word_count || 0}</div>
                        <div class="label">Total Words</div>
                    </div>
                    <div class="metric-box">
                        <h3>Page Authority</h3>
                        <div class="value">${authority.page_authority_est || 0}</div>
                        <div class="label">PA Estimate</div>
                    </div>
                    <div class="metric-box">
                        <h3>Speed Score</h3>
                        <div class="value">${greyguru.performance?.estimated_speed_score || 0}</div>
                        <div class="label">Performance</div>
                    </div>
                </div>
                
                <div class="section">
                    <h2>📊 Core Metrics</h2>
                    <p><strong>Title:</strong> ${core.title || 'N/A'}</p>
                    <p><strong>Meta Description:</strong> ${core.meta_description || 'N/A'}</p>
                    <p><strong>H1 Count:</strong> ${core.h1_count || 0} | <strong>H2 Count:</strong> ${core.h2_count || 0}</p>
                    <p><strong>Internal Links:</strong> ${core.internal_link_count || 0} | <strong>External Links:</strong> ${core.external_link_count || 0}</p>
                </div>
                
                <div class="section">
                    <h2>🎯 Authority Metrics</h2>
                    <p><strong>Domain Authority:</strong> ${authority.domain_authority_est || 0}</p>
                    <p><strong>Trust Flow:</strong> ${authority.trust_flow_est || 0}</p>
                    <p><strong>Citation Flow:</strong> ${authority.citation_flow_est || 0}</p>
                </div>
                
                <div class="section">
                    <h2>🛠️ Tech Stack</h2>
                    <p><strong>CMS:</strong> ${tech.cms || 'Unknown'}</p>
                    ${tech.frameworks?.length ? `<p><strong>Frameworks:</strong> ${tech.frameworks.map(f => `<span class="tag">${f}</span>`).join('')}</p>` : ''}
                    ${tech.analytics?.length ? `<p><strong>Analytics:</strong> ${tech.analytics.map(a => `<span class="tag">${a}</span>`).join('')}</p>` : ''}
                </div>
                
                ${opportunities.length ? `
                <div class="section">
                    <h2>💡 Opportunities</h2>
                    ${opportunities.slice(0, 10).map(opp => `
                        <div class="opportunity ${opp.impact}">
                            <strong>${opp.issue}</strong> (Impact: ${opp.impact})
                            <p style="margin-top: 5px; font-size: 0.9em;">${opp.fix}</p>
                        </div>
                    `).join('')}
                </div>
                ` : ''}
                
                <div class="section">
                    <h2>📥 Download Results</h2>
                    <a href="/api/download/${data.domain}" class="download-btn" target="_blank">Download JSON</a>
                </div>
            `;
            
            document.getElementById('results').innerHTML = html;
        }
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return HTML_TEMPLATE

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    try:
        data = request.get_json()
        domain = data.get('domain', '').strip()
        
        if not domain:
            return jsonify({'error': 'No domain provided'}), 400
        
        # Normalize and fetch
        url = normalize_url(domain)
        domain_clean = extract_domain(url)
        
        soup, status_code, raw_html = fetch_html(url)
        
        # Analyze
        result = analyze_domain(domain_clean, soup, raw_html, url)
        result['fetch_status'] = status_code
        result['analyzed_at'] = datetime.now().isoformat()
        
        # Save to file
        output_file = app.config['OUTPUT_DIR'] / f"{domain_clean.replace('.', '_')}.json"
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2)
        
        return jsonify(result)
        
    except FetchError as e:
        return jsonify({'error': f'Failed to fetch domain: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/api/download/<domain>')
def download_result(domain):
    try:
        filename = f"{domain.replace('.', '_')}.json"
        file_path = app.config['OUTPUT_DIR'] / filename
        
        if not file_path.exists():
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(file_path, as_attachment=True, download_name=filename)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 SEO UNIFICATION ENGINE - WEB UI")
    print("="*60)
    print("\nStarting server...")
    print("Open your browser to: http://localhost:5000")
    print("\nPress Ctrl+C to stop\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
