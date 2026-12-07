import os, json, sys, subprocess, tempfile, ast, urllib.request, urllib.error, threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from serial.tools import list_ports
ROOT=Path(__file__).resolve().parent
LOCK=threading.Lock()
class Handler(BaseHTTPRequestHandler):
    def reply(self,data,status=200):
        b=json.dumps(data,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path=='/':
            self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write((ROOT/'index.html').read_bytes())
        elif self.path=='/ports': self.reply([{'port':p.device,'name':p.description} for p in list_ports.comports()])
        else: self.reply({'error':'Not found'},404)
    def do_POST(self):
        try:
            if self.headers.get('Origin') not in (None,'http://127.0.0.1:8765'): raise ValueError('來源不允許')
            n=int(self.headers.get('Content-Length',0));
            if not 0<n<100000: raise ValueError('資料長度不符')
            d=json.loads(self.rfile.read(n))
            if self.path=='/generate':
                key=os.environ.get('OPENAI_API_KEY','')
                if not key: raise ValueError('尚未設定 OPENAI_API_KEY，請重新啟動。')
                prompt='你是 ESP32 MicroPython 工程師。只輸出純 Python 程式碼，不要 Markdown。依使用者需求與接線生成程式；未知接腳或缺少外部函式庫時以註解清楚提示，不猜測危險接線。不執行網路下載、不刪除板上檔案。避免無限高速迴圈。'
                body={'model':os.environ.get('OPENAI_MODEL','gpt-4.1-mini'),'instructions':prompt,'input':str(d['request'])+'\n接線資訊：'+str(d.get('pins','')),'max_output_tokens':3500}
                req=urllib.request.Request('https://api.openai.com/v1/responses',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
                with urllib.request.urlopen(req,timeout=90) as r: result=json.load(r)
                if result.get('status')!='completed': raise ValueError('AI 未完成生成，請縮短需求重試')
                code='\n'.join(c['text'] for item in result.get('output',[]) for c in item.get('content',[]) if c.get('type')=='output_text').strip()
                if code.startswith('```'): code='\n'.join(code.splitlines()[1:-1])
                if not code: raise ValueError('AI 未回傳程式碼')
                self.reply({'code':code})
            elif self.path=='/upload':
                port=d['port']; code=d['code']; ast.parse(code)
                if port not in [p.device for p in list_ports.comports()]: raise ValueError('找不到指定序列埠')
                with LOCK, tempfile.TemporaryDirectory() as tmp:
                    f=Path(tmp)/'ai_program.py'; f.write_text(code,encoding='utf-8')
                    cmd=[sys.executable,'-m','mpremote','connect',port,'fs','cp',str(f),':ai_program.py']
                    r=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=40)
                    if r.returncode: raise ValueError(r.stdout+'\n'+r.stderr)
                    self.reply({'message':'已寫入 ai_program.py（原 main.py 不變）。\n'+r.stdout})
            elif self.path=='/run':
                port=d['port']
                if port not in [p.device for p in list_ports.comports()]: raise ValueError('找不到指定序列埠')
                with LOCK:
                    r=subprocess.run([sys.executable,'-m','mpremote','connect',port,'exec',"exec(open('ai_program.py').read())"],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=12)
                    self.reply({'message':r.stdout+'\n'+r.stderr,'ok':r.returncode==0})
            else: self.reply({'error':'Not found'},404)
        except subprocess.TimeoutExpired: self.reply({'error':'操作逾時。若程式持續迴圈，請檢查板上實際輸出；可按 EN 重啟。'},400)
        except urllib.error.HTTPError as e: self.reply({'error':f'OpenAI API 錯誤 HTTP {e.code}，請檢查金鑰、帳戶額度與模型權限。'},400)
        except Exception as e: self.reply({'error':str(e)},400)
if __name__=='__main__':
    print('Open http://127.0.0.1:8765 in Chrome or Edge')
    ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
