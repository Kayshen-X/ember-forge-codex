import http.client
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import threading
import unittest

ROOT=Path(__file__).resolve().parents[1]
PLUGIN=ROOT/'plugins/ember-forge'
SPEC=importlib.util.spec_from_file_location('ember_studio',PLUGIN/'studio/launch.py')
studio=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(studio)


class StudioTest(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.workspace=Path(self.temp.name)/'本地 工作区'
        self.app=studio.Studio(self.workspace,'not-a-godot-binary-11111')

    def test_start_without_engine(self):
        state=self.app.action({})
        self.assertFalse(self.workspace.exists())
        self.assertIsNone(state['godot'])
        self.assertEqual(len(state['scenes']),9)
        self.assertEqual(len({s['digest'] for s in state['scenes']}),9)
        for s in state['scenes']:
            self.assertEqual((s['width'],s['height']),(1280,720))
        for cmd in ['capture','test','play','not-a-command']:
            with self.assertRaises(ValueError):self.app.action({'cmd':cmd})

    def test_creation_and_containment(self):
        for name in ['.hidden','..','/tmp/fake','../child','a/b','foo\\file','AUX','nul.txt','f'*25,'']:
            with self.assertRaises(ValueError):self.app.action({'cmd':'create','name':name})
        data={'cmd':'create','name':'样例 3'}
        info=self.app.action(data)
        self.assertTrue(info['template'])
        self.assertEqual(info['project'],data['name'])
        self.assertTrue(all('url' not in s for s in info['scenes']))
        for f in ['cast.png','terrace.png']:
            self.assertEqual((Path(info['path'])/'art'/f).read_bytes(),(studio.SAMPLE/'art'/f).read_bytes())
        with self.assertRaises(ValueError):self.app.action(data)
        with self.assertRaises(ValueError):self.app.action({'key':'../demo'})
        with self.assertRaises(ValueError):studio.Studio(Path(info['path'])/'tmp',None)

    def test_existing_game_is_not_the_demo(self):
        project=Path(self.temp.name)/'another project'
        project.mkdir()
        (project/'project.godot').write_text('[application]\nconfig/name="Another"\n')
        app=studio.Studio(self.workspace,'missing-godot',project)
        info=app.action({})
        self.assertFalse(info['template'])
        self.assertEqual(info['scenes'],[{'case':'main','name':'主场景'}])
        self.assertEqual(info['project'],'Another')
        self.assertFalse(self.workspace.exists())

    def test_review_digest(self):
        shot=self.app.state('demo')['scenes'][0]
        data={'cmd':'review','case':shot['case'],'digest':shot['digest'],'flags':['pass','fail','','pass'],'note':'字太小'}
        state=self.app.action(data)
        self.assertEqual(state['scenes'][0]['review']['note'],'字太小')
        self.assertEqual(state['scenes'][1]['review'],{})
        for patch in [{'flags':['pass']},{'case':'../file'},{'digest':'changed'},{'note':'a'*641}]:
            with self.assertRaises(ValueError):self.app.action({**data,**patch})

    def test_studio_http(self):
        with studio.serve(self.app) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            def request(method,route,headers={}):
                conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=5)
                try:
                    conn.request(method,route,'{}' if method=='POST' else None,headers)
                    resp=conn.getresponse()
                    return resp.status,resp.read()
                finally:conn.close()
            try:
                self.assertIn(self.app.token.encode(),request('GET','/')[1])
                self.assertEqual(request('GET','/../launch.py')[0],404)
                self.assertEqual(request('GET','/',{'Host':'example.com'})[0],403)
                self.assertEqual(request('POST','/api')[0],403)
                headers={'Origin':'http://'+server.host,'Content-Type':'application/json','X-Ember':self.app.token}
                self.assertEqual(request('POST','/api',{**headers,'Origin':'https://example.org'})[0],403)
                status,payload=request('POST','/api',headers)
                self.assertEqual(status,200)
                link=json.loads(payload)['scenes'][0]['url']
                self.assertEqual(request('GET',link)[1][:8],b'\x89PNG\r\n\x1a\n')
                for path in studio.STATIC:
                    self.assertEqual(request('GET',path)[0],200)
            finally:
                server.shutdown()
                thread.join(timeout=3)
