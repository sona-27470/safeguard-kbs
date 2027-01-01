import json
import threading
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from safeguard_app import create_server
from safeguard.scenarios import baseline


class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=create_server(0)
        cls.url=f'http://127.0.0.1:{cls.server.server_address[1]}'
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()

    def request(self,path,body=None,headers=None):
        try:
            with urlopen(Request(self.url+path,data=body,headers=headers or {}),timeout=5) as r:
                return r.status,r.headers,r.read()
        except HTTPError as e:
            return e.code,e.headers,e.read()

    def test_static_assets(self):
        for path,mime in [('/','text/html'),('/style.css','text/css'),('/app.js','application/javascript')]:
            status,h,body=self.request(path)
            self.assertEqual(status,200);self.assertIn(mime,h['Content-Type']);self.assertTrue(body)
            self.assertEqual(h['Cache-Control'],'no-store');self.assertIn("frame-ancestors 'none'",h['Content-Security-Policy'])

    def test_knowledge(self):
        status,_,body=self.request('/api/knowledge');self.assertEqual(status,200)
        data=json.loads(body);self.assertEqual(len(data['rules']),38);self.assertEqual(len(data['scenarios']),4)

    def test_inference(self):
        body=json.dumps({'answers':{**baseline(),'B01':['threatened_to_kill'],'B02':True}}).encode()
        status,_,raw=self.request('/api/assess',body,{'Content-Type':'application/json','Origin':self.url})
        self.assertEqual(status,200);result=json.loads(raw);self.assertTrue(result['critical_fired']);self.assertEqual(len(result['proofs']),38)

    def test_invalid_json_and_answers(self):
        for body in [b'{',b'{"answers":{"B04":99}}',b'{"extra":1}',b'{"answers":null}']:
            self.assertEqual(self.request('/api/assess',body,{'Content-Type':'application/json'})[0],400)

    def test_origin_host_and_path_restrictions(self):
        self.assertEqual(self.request('/api/assess',b'{}',{'Content-Type':'application/json','Origin':'https://example.com'})[0],403)
        self.assertEqual(self.request('/',headers={'Host':'example.com'})[0],403)
        self.assertEqual(self.request('/safeguard/knowledge.json')[0],404)
        self.assertEqual(self.request('/../../README.md')[0],404)

    def test_request_size_and_content_type(self):
        self.assertEqual(self.request('/api/assess',b'x'*17000,{'Content-Type':'application/json'})[0],413)
        self.assertEqual(self.request('/api/assess',b'{}',{'Content-Type':'text/plain'})[0],415)
