#!/usr/bin/env python3
"""
Feature Namer Web UI - zero dependency, stdlib only
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote_plus
import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from namer import generate_names

HTML = """<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>产品功能命名生成器</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #f5f7fa; color: #333; }
  .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 2rem; text-align: center; }
  .header h1 { font-size: 1.8rem; margin-bottom: 0.5rem; }
  .header p { opacity: 0.85; font-size: 0.95rem; }
  .container { max-width: 900px; margin: 2rem auto; padding: 0 1rem; }
  .card { background: white; border-radius: 12px; padding: 1.5rem; box-shadow: 0 2px 12px rgba(0,0,0,0.08); margin-bottom: 1.5rem; }
  label { display: block; font-weight: 600; margin-bottom: 0.4rem; color: #555; font-size: 0.9rem; }
  input, textarea, select {
    width: 100%; padding: 0.65rem 0.9rem; border: 1px solid #ddd; border-radius: 8px;
    font-size: 0.95rem; transition: border-color 0.2s; background: #fafafa;
  }
  input:focus, textarea:focus, select:focus { outline: none; border-color: #667eea; background: white; }
  textarea { resize: vertical; min-height: 80px; }
  .form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-top: 1rem; }
  button {
    display: block; width: 100%; padding: 0.8rem; margin-top: 1.2rem;
    background: linear-gradient(135deg, #667eea, #764ba2); color: white;
    border: none; border-radius: 8px; font-size: 1rem; font-weight: 600;
    cursor: pointer; transition: opacity 0.2s;
  }
  button:hover { opacity: 0.9; }
  .results { display: none; }
  .name-card {
    border: 1px solid #eee; border-radius: 10px; padding: 1rem 1.2rem;
    margin-bottom: 0.8rem; transition: box-shadow 0.2s;
  }
  .name-card:hover { box-shadow: 0 4px 16px rgba(102,126,234,0.15); }
  .name-header { display: flex; align-items: center; gap: 0.8rem; margin-bottom: 0.5rem; }
  .rank { background: #667eea; color: white; width: 28px; height: 28px; border-radius: 50%; display:flex; align-items:center; justify-content:center; font-size:0.8rem; font-weight:700; flex-shrink:0; }
  .name-text { font-size: 1.2rem; font-weight: 700; color: #333; }
  .dim-badge { padding: 0.2rem 0.7rem; border-radius: 20px; font-size: 0.75rem; font-weight: 600; }
  .直白型 { background: #e3f2fd; color: #1565c0; }
  .隐喻型 { background: #f3e5f5; color: #6a1b9a; }
  .情感型 { background: #fce4ec; color: #880e4f; }
  .动词型 { background: #e8f5e9; color: #1b5e20; }
  .rationale { font-size: 0.88rem; color: #666; margin: 0.4rem 0; line-height: 1.5; }
  .scores { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-top: 0.6rem; }
  .score-badge { background: #f5f5f5; border-radius: 6px; padding: 0.2rem 0.5rem; font-size: 0.78rem; color: #555; }
  .score-badge.high { background: #e8f5e9; color: #2e7d32; }
  .feas { display: flex; gap: 0.5rem; margin-top: 0.4rem; font-size: 0.8rem; }
  .feas span { padding: 0.15rem 0.5rem; border-radius: 4px; }
  .ok { background: #e8f5e9; color: #2e7d32; }
  .warn { background: #fff3e0; color: #e65100; }
  .examples { display: grid; grid-template-columns: repeat(3,1fr); gap: 0.8rem; margin-top: 0.5rem; }
  .example { background: #f5f7fa; border-radius: 8px; padding: 0.7rem; cursor: pointer; border: 2px solid transparent; transition: border-color 0.2s; }
  .example:hover { border-color: #667eea; }
  .example h4 { font-size: 0.82rem; font-weight: 700; margin-bottom: 0.3rem; color: #667eea; }
  .example p { font-size: 0.78rem; color: #666; }
  .loading { text-align: center; padding: 2rem; color: #888; display: none; }
  .error { background: #ffebee; border: 1px solid #f44336; border-radius: 8px; padding: 1rem; color: #c62828; display: none; }
  @media(max-width:600px){.form-row{grid-template-columns:1fr;}.examples{grid-template-columns:1fr;}}
</style>
</head>
<body>
<div class="header">
  <h1>🏷️ 产品功能命名生成器</h1>
  <p>输入功能描述，AI风格命名引擎为你生成10个多维度命名方案</p>
</div>
<div class="container">
  <div class="card">
    <label>功能描述 *</label>
    <textarea id="desc" placeholder="例如：帮助团队管理和追踪项目任务的看板工具"></textarea>
    <div class="form-row">
      <div>
        <label>品牌调性（可选）</label>
        <select id="tone">
          <option value="">不限</option>
          <option value="professional">专业/企业级</option>
          <option value="playful">活泼/消费级</option>
          <option value="minimal">简洁/极简</option>
          <option value="enterprise">大企业/B端</option>
          <option value="consumer">面向普通用户</option>
        </select>
      </div>
      <div>
        <label>目标用户（可选）</label>
        <input id="user" type="text" placeholder="例如：企业员工、设计师、开发者">
      </div>
    </div>
    <button onclick="generate()">✨ 生成命名方案</button>
  </div>

  <div class="card">
    <b>🎯 3个场景示例（点击填入）</b>
    <div class="examples" style="margin-top:0.8rem">
      <div class="example" onclick="fillExample(0)">
        <h4>📋 任务管理</h4>
        <p>帮助团队管理和追踪项目任务，支持看板和甘特图</p>
      </div>
      <div class="example" onclick="fillExample(1)">
        <h4>🤖 智能客服</h4>
        <p>基于知识库自动回答用户常见问题，减少人工客服压力</p>
      </div>
      <div class="example" onclick="fillExample(2)">
        <h4>📊 数据分析</h4>
        <p>将原始数据自动生成可视化报表，帮助业务决策</p>
      </div>
    </div>
  </div>

  <div class="loading" id="loading">⏳ 生成中，请稍候...</div>
  <div class="error" id="error"></div>

  <div class="results" id="results">
    <div class="card">
      <b>📋 评估框架说明</b>
      <div style="margin-top:0.8rem;font-size:0.88rem;color:#555;line-height:1.7">
        <b>记忆力</b>：名称长度（5-8字符最优）<br>
        <b>可发音性</b>：元音比例与辅音连缀分析<br>
        <b>商标潜力</b>：是否含通用词（通用词注册风险高）<br>
        <b>品牌契合</b>：是否符合当代产品命名规律
      </div>
    </div>
    <div id="name-list"></div>
  </div>
</div>

<script>
const EXAMPLES = [
  {desc:"帮助团队管理和追踪项目任务，支持看板和甘特图", tone:"professional", user:"企业员工"},
  {desc:"基于知识库自动回答用户常见问题，减少人工客服压力", tone:"consumer", user:"电商用户"},
  {desc:"将原始数据自动生成可视化报表，帮助业务决策", tone:"enterprise", user:"业务分析师"},
];
function fillExample(i){
  document.getElementById('desc').value=EXAMPLES[i].desc;
  document.getElementById('tone').value=EXAMPLES[i].tone;
  document.getElementById('user').value=EXAMPLES[i].user;
}
async function generate(){
  const desc=document.getElementById('desc').value.trim();
  if(!desc){alert('请输入功能描述');return;}
  const tone=document.getElementById('tone').value;
  const user=document.getElementById('user').value;
  document.getElementById('loading').style.display='block';
  document.getElementById('results').style.display='none';
  document.getElementById('error').style.display='none';
  try{
    const params=new URLSearchParams({desc,tone,user});
    const r=await fetch('/api/generate?'+params);
    const data=await r.json();
    if(data.error){throw new Error(data.error);}
    renderResults(data.results);
    document.getElementById('results').style.display='block';
  }catch(e){
    document.getElementById('error').textContent='错误：'+e.message;
    document.getElementById('error').style.display='block';
  }finally{
    document.getElementById('loading').style.display='none';
  }
}
function renderResults(results){
  const list=document.getElementById('name-list');
  list.innerHTML=results.map((r,i)=>`
    <div class="name-card">
      <div class="name-header">
        <div class="rank">#${i+1}</div>
        <div class="name-text">${r.name}</div>
        <span class="dim-badge ${r.dimension}">${r.dimension}</span>
      </div>
      <div class="rationale">${r.rationale}</div>
      <div class="scores">
        <span class="score-badge ${r.scores.memorability>=7?'high':''}">记忆 ${r.scores.memorability}</span>
        <span class="score-badge ${r.scores.pronounceability>=7?'high':''}">发音 ${r.scores.pronounceability}</span>
        <span class="score-badge ${r.scores.trademark_potential>=7?'high':''}">商标 ${r.scores.trademark_potential}</span>
        <span class="score-badge ${r.scores.brand_fit>=7?'high':''}">品牌 ${r.scores.brand_fit}</span>
        <span class="score-badge" style="font-weight:700">综合 ${r.scores.overall}</span>
      </div>
      <div class="feas">
        <span class="${r.feasibility.pronounceable?'ok':'warn'}">${r.feasibility.pronounceable?'✓ 易发音':'✗ 发音难'}</span>
        <span class="${r.feasibility.memorable?'ok':'warn'}">${r.feasibility.memorable?'✓ 易记忆':'✗ 难记忆'}</span>
        <span class="${r.feasibility.trademark_safe?'ok':'warn'}">${r.feasibility.trademark_safe?'✓ 商标友好':'⚠ 注册风险'}</span>
      </div>
    </div>
  `).join('');
}
</script>
</body>
</html>"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # suppress access logs

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == '/api/generate':
            params = parse_qs(parsed.query)
            desc = unquote_plus(params.get('desc', [''])[0])
            tone = unquote_plus(params.get('tone', [''])[0]) or None
            user = unquote_plus(params.get('user', [''])[0]) or None
            try:
                results = generate_names(desc, tone, user)
                body = json.dumps({'results': results}, ensure_ascii=False).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Content-Length', len(body))
                self.end_headers()
                self.wfile.write(body)
            except Exception as e:
                body = json.dumps({'error': str(e)}).encode()
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(body)
        else:
            body = HTML.encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', len(body))
            self.end_headers()
            self.wfile.write(body)

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    server = HTTPServer(('0.0.0.0', port), Handler)
    print(f'Feature Namer running on http://0.0.0.0:{port}')
    server.serve_forever()
