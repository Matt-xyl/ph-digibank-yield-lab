"""Optional loopback-only HTTP API + preview for Deposit calculator. Front end also runs entirely on GitHub Pages or file://."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from urllib.parse import urlsplit
from fractions import Fraction
from portfolio import P,oracle,round_cents
import json,sys
def pack(v):
 if isinstance(v,Fraction):return {'numerator':str(v.numerator),'denominator':str(v.denominator),'rounded_cents':round_cents(v)}
 if isinstance(v,dict):return {k:pack(x) for k,x in v.items()}
 return v
class Handler(SimpleHTTPRequestHandler):
 def do_POST(self):
  def reply(code,data):
   body=json.dumps(data,separators=(',',':')).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
  if self.path!='/api/optimize':return reply(404,{'error':'unknown endpoint'})
  try:
   origin=self.headers.get('Origin')
   if origin and urlsplit(origin).netloc!=self.headers.get('Host'):return reply(403,{'error':'local same-origin requests only'})
   if self.headers.get_content_type()!='application/json':return reply(415,{'error':'JSON content type required'})
   n=int(self.headers.get('Content-Length','0'))
   if not 0<n<=4096:return reply(413,{'error':'body must be 1–4096 bytes'})
   args=json.loads(self.rfile.read(n))
   if not isinstance(args,dict) or 'deposit' not in args or set(args)-{'deposit','days','mode','drag','transfers','enabled','max_banks'}:raise ValueError('unknown or missing field')
   result=oracle(**args);result['gain_over_best_single']=result['best']['net']-result['single']['net'];reply(200,pack(result))
  except (TypeError,ValueError,KeyError,IndexError,UnicodeError) as e:reply(400,{'error':str(e)})
if __name__=='__main__':
 port=int(sys.argv[1]) if len(sys.argv)>1 else 8124
 with ThreadingHTTPServer(('127.0.0.1',port),partial(Handler,directory=str(P))) as srv:
  print(f'Local preview and API: http://127.0.0.1:{srv.server_port}/',flush=True);srv.serve_forever()
