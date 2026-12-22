#!/usr/bin/env python3
"""Local, on-demand Ember Forge studio. No external services or runtime packages."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import webbrowser

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SKILLS = ROOT / 'skills'
SAMPLE = SKILLS / 'godot-prototype/assets/lantern-pass'
CHECK = SKILLS / 'godot-release/scripts/godot_check.py'
CAPTURE = SKILLS / 'godot-presentation/scripts/capture.gd'
SCENES = {'keeper': '赤獠守关', 'gate': '月门岔路', 'cooldown': '灯鸣与闪避',
          'opening': '初入渡口', 'warning': '灯妖锁定', 'paused': '暂歇',
          'edge': '贴边预警', 'lost': '熄灯重试', 'won': '渡口重明'}
SIZES = ('960x540','1280x720','1600x900')
TYPES = {'.png':'image/png', '.js':'text/javascript; charset=utf-8',
         '.css':'text/css; charset=utf-8', '.html':'text/html; charset=utf-8'}
STATIC = {'/': HERE/'index.html','/app.js': HERE/'app.js','/studio.css': HERE/'studio.css',
          '/icon.png': ROOT/'assets/icon.png','/cast.png': SAMPLE/'art/cast.png',
          '/terrace.png': SAMPLE/'art/terrace.png'}


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem,path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check = load(CHECK)
prototype = load(SKILLS/'godot-prototype/scripts/create_slice.py')


def identifier(path):
    return hashlib.sha256(str(path).encode()).hexdigest()[:16]


def project_title(value):
    name = value.strip()
    if (not 1 <= len(name) <= 24 or not name.isprintable() or
        re.search(r'[\\/:*?"<>|]',name) or name.startswith(('.', '-')) or name.endswith('.') or
        re.fullmatch(r'(?i)(CON|AUX|PRN|NUL|COM\d|LPT\d)(\..*)?',name)):
        raise ValueError('请输入 1 至 24 个字符的工程名，不含路径、特殊文件名或隐藏前缀。')
    return name


def png_info(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 24*1024*1024:
        raise ValueError('截图路径无效或文件过大')
    data = path.read_bytes()
    if len(data)<64 or not data.startswith(b'\x89PNG\r\n\x1a\n') or data[12:16]!=b'IHDR':
        raise ValueError('取帧没有返回有效的 PNG')
    w,h = struct.unpack('>II',data[16:24])
    return hashlib.sha256(data).hexdigest(), w, h


def save_record(path,record):
    path.parent.mkdir(exist_ok=True,parents=True)
    tmp = path.with_suffix('.'+secrets.token_hex(6))
    with tmp.open('x',encoding='utf-8') as f:
        json.dump(record,f,ensure_ascii=False,indent=2)
    tmp.replace(path)


class Studio:
    def __init__(self,workspace,exe,initial=None):
        self.workspace = workspace.expanduser().resolve()
        if self.workspace.is_relative_to(ROOT) or any((p/'project.godot').is_file() for p in [self.workspace,*self.workspace.parents]):
            raise ValueError('工作区要设在插件目录和 Godot 工程之外。')
        self.executable = check.engine(exe)
        self.engine = None
        if self.executable:
            try:
                raw = subprocess.check_output([self.executable,'--version'],timeout=8,text=True).strip()
                if re.match(r'^4\.',raw): self.engine = raw.split('.stable')[0].splitlines()[0]
            except (OSError,subprocess.SubprocessError):
                pass
        self.start = 'demo'
        self.other = {}
        if initial:
            src = check.identify(initial.expanduser().resolve())
            if src!=SAMPLE:
                self.start=identifier(src)
                self.other[self.start]=src
        self.frames={}
        self.lock=threading.Lock()
        self.playing={}
        self.token=secrets.token_hex(24)
        self.last=time.monotonic()

    def catalog(self):
        projects={'demo':SAMPLE,**self.other}
        if self.workspace.is_dir():
            for p in sorted(self.workspace.iterdir()):
                if not p.name.startswith('.') and not p.is_symlink() and (p/'project.godot').is_file() and not (p/'project.godot').is_symlink():
                    projects[identifier(p)]=p
        return projects

    def folder(self,key):
        dest=self.workspace/'.ember-forge'/key
        if not dest.resolve().is_relative_to(self.workspace) or dest.parent.is_symlink() or dest.is_symlink():
            raise ValueError('工作区记录目录不应是符号链接。')
        return dest

    @staticmethod
    def scenes(project):
        if (project/'tests/play.gd').is_file() and (project/'watch.gd').is_file():
            if ('LANTERN_CHECK' in (project/'tests/play.gd').read_text(encoding='utf-8',errors='replace')
                    and 'func ef_preview(' in (project/'watch.gd').read_text(encoding='utf-8',errors='replace')):
                return SCENES
        return {'main':'主场景'}

    def state(self,key):
        catalog=self.catalog()
        if key not in catalog:raise ValueError('找不到工程，请刷新后重新选择。')
        project=catalog[key]
        info=check.inspect(project)
        folder=self.folder(key)
        entries=[]
        for case,label in self.scenes(project).items():
            entry={'case':case,'name':label}
            latest=folder/(case+'.json')
            path=None
            if latest.is_file() and not latest.is_symlink():
                record=json.loads(latest.read_text(encoding='utf-8'))
                if re.fullmatch('[0-9a-f]{16}',record['id']):
                    path=folder/record['id']/'frames/frame.png'
                    if not path.resolve().is_relative_to(folder):raise ValueError('取帧路径异常')
                    entry['date']=record['date']
            elif key=='demo':
                path=ROOT/'assets'/('lantern.png' if case=='keeper' else case+'.png')
            if path and path.is_file():
                digest,w,h=png_info(path)
                link='/frames/'+digest+'.png'
                self.frames[link]=path
                review=folder/(case+'-'+digest+'.json')
                entry.update(url=link,digest=digest,width=w,height=h,
                             review=json.loads(review.read_text(encoding='utf-8')) if review.is_file() and not review.is_symlink() else {})
            entries.append(entry)
        history=folder/'test.json'
        result=json.loads(history.read_text(encoding='utf-8')) if history.is_file() and not history.is_symlink() else None
        return dict(key=key,project='灯火渡' if key=='demo' else info['name'] or project.name,
                    projects=[dict(key=k,title='灯火渡 · 内置样例' if k=='demo' else p.name) for k,p in catalog.items()],
                    path=str(project),workspace=str(self.workspace),godot=self.engine,tool=self.executable,
                    template=self.scenes(project)==SCENES,scenes=entries,test=result,
                    viewport=[info['width'],info['height']],main=info['main'],presets=len(info['presets']))

    def run_check(self,key,case=None,size=None):
        project=self.catalog()[key]
        template=self.scenes(project)==SCENES
        job=secrets.token_hex(8)
        folder=self.folder(key)
        out=folder/job
        cmd=[sys.executable,'-B',str(CHECK),str(project),'--godot',self.executable,'--out',str(out)]
        if case:
            if case not in self.scenes(project) or size not in SIZES:raise ValueError('场景或尺寸无效')
            cmd+=['--mode','capture','--resolution',size,'--script',str(CAPTURE),'--frames','16' if template else '75']
            if template:cmd+=['--','--sandbox','--ef-case='+case]
        elif template:
            cmd+=['--mode','test','--script',str(project/'tests/play.gd'),'--expect','LANTERN_CHECK failures=0','--','--sandbox']
        else:
            cmd+=['--mode','smoke','--frames','120']
        proc=subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace',timeout=300)
        stamp=time.strftime('%Y-%m-%d %H:%M:%S')
        report_file=out/'report.json'
        report=json.loads(report_file.read_text(encoding='utf-8')) if report_file.is_file() else {}
        if proc.returncode or not report.get('passed'):
            errors=[message for s in report.get('steps',[]) for message in s.get('errors',[])]
            reason=(' · '.join(errors) or proc.stderr or proc.stdout or '未出现通过标记')[-420:]
            if not case:save_record(folder/'test.json',dict(ok=False,date=stamp,error=reason,folder=str(out)))
            raise ValueError('Godot 检查未通过。'+reason)
        if case:
            frame=out/'frames/frame.png'
            if not frame.resolve().is_relative_to(out.resolve()):raise ValueError('截图路径异常')
            png_info(frame)
            save_record(folder/(case+'.json'),dict(id=job,date=stamp))
        else:
            samples=[]
            if template:
                for row in (out/'test.log').read_text(encoding='utf-8').splitlines():
                    if row.startswith('SAMPLE '): samples.append(json.loads(row[7:]))
                if (len(samples)!=6 or {(s['seed'],s['route']) for s in samples}!={(s,r) for s in (43,71,112) for r in (0,1)}
                    or any(s['end']!='win' for s in samples)):
                    save_record(folder/'test.json',dict(ok=False,date=stamp,error='没有完整通过两条分支的六组样本',folder=str(out)))
                    raise ValueError('没有完整通过两条分支的六组样本')
            save_record(folder/'test.json',dict(ok=True,date=stamp,samples=samples,folder=str(out)))

    def play(self,key):
        if key in self.playing and self.playing[key].poll() is None:
            raise ValueError('游戏正在运行，切换回游戏窗口即可。')
        tmp=tempfile.TemporaryDirectory(prefix='ember-play-')
        base=Path(tmp.name)
        proc=None
        try:
            game=base/'game'
            shutil.copytree(self.catalog()[key],game,ignore=check.omit)
            env=os.environ.copy()
            for k in ('HOME','USERPROFILE','APPDATA','LOCALAPPDATA','XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME'):
                home=base/('home' if k in ('HOME','USERPROFILE') else k)
                home.mkdir(exist_ok=True)
                env[k]=str(home)
            cmd=[self.executable,'--path',str(game)]
            stage=check.invoke(cmd+['--headless','--editor','--import'],base,env,base,'import',120)
            if not stage['passed']:raise ValueError('工程导入失败。'+' '.join(stage['errors'])[:320])
            with (base/'play.log').open('w') as log:
                proc=subprocess.Popen(cmd,cwd=base,env=env,stdout=log,stderr=subprocess.STDOUT)
            self.playing[key]=proc
            time.sleep(.7)
            if proc.poll() is not None:
                raise ValueError('游戏提前退出。'+(base/'play.log').read_text(errors='replace')[-350:])
        except Exception:
            tmp.cleanup()
            raise
        def finish():
            proc.wait()
            tmp.cleanup()
        threading.Thread(target=finish,daemon=False).start()

    def action(self,data):
        key=data.get('key') or self.start
        cmd=data.get('cmd','status')
        if not isinstance(key,str) or key not in self.catalog():raise ValueError('未找到指定的工程。')
        if cmd=='create':
            name=project_title(str(data.get('name','')))
            project=self.workspace/name
            if project.exists() or project.is_symlink():raise ValueError('同名目录已存在，请换一个名称。')
            prototype.create(project,name)
            key=identifier(project)
        elif cmd in ('play','test','capture'):
            if not self.engine:raise ValueError('未找到 Godot 4，请在环境信息里查看配置方法。')
            if cmd=='play':self.play(key)
            elif cmd=='test':self.run_check(key)
            else:self.run_check(key,str(data.get('case') or 'invalid'),data.get('size'))
        elif cmd=='review':
            case=data.get('case')
            current=next((s for s in self.state(key)['scenes'] if s['case']==case),{})
            if not current.get('digest') or current['digest']!=data.get('digest'):
                raise ValueError('画面已更新，请刷新后再评审。')
            flags=data.get('flags',[])
            note=data.get('note','')
            if not isinstance(note,str) or len(note)>640 or not isinstance(flags,list) or len(flags)!=4 or not all(x in ('pass','fail','') for x in flags):
                raise ValueError('评审数据无效。')
            save_record(self.folder(key)/(case+'-'+current['digest']+'.json'),
                        dict(flags=flags,note=note,date=time.strftime('%Y-%m-%d %H:%M:%S')))
        elif cmd!='status':
            raise ValueError('未知操作')
        return self.state(key)


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass

    def send_content(self,content,kind='application/json; charset=utf-8',code=200):
        self.send_response(code)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(content)))
        self.send_header('Cache-Control','no-store' if kind!='image/png' else 'private, max-age=600')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'none'")
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('Referrer-Policy','no-referrer')
        self.end_headers()
        self.wfile.write(content)

    def error(self,code,message):
        self.send_content(json.dumps(dict(error=message)).encode(),code=code)

    def local(self):
        return self.headers.get('Host')==self.server.host and self.headers.get('Sec-Fetch-Site') not in ('cross-site','same-site')

    def do_GET(self):
        if self.headers.get('Host')!=self.server.host:return self.error(403,'仅允许本机工作台访问。')
        s=self.server.studio
        path=STATIC.get(self.path) or s.frames.get(self.path)
        if not path or not path.is_file() or path.is_symlink():return self.error(404,'未找到该文件。')
        data=path.read_bytes()
        if self.path=='/':
            data=data.replace(b'__FORGE_TOKEN__',s.token.encode())
            s.last=time.monotonic()
        elif self.path.startswith('/frames/') and self.path!='/frames/'+hashlib.sha256(data).hexdigest()+'.png':
            return self.error(409,'画面已更新，请刷新。')
        self.send_content(data,TYPES[path.suffix])

    def do_POST(self):
        s=self.server.studio
        if (not self.local() or self.headers.get('Origin')!='http://'+self.server.host or
            not secrets.compare_digest(self.headers.get('X-Ember','').encode(),s.token.encode())):
            return self.error(403,'会话已失效，请重新打开工作台。')
        if self.path!='/api' or self.headers.get_content_type()!='application/json':return self.error(404,'未知接口。')
        if not s.lock.acquire(False):return self.error(409,'工坊正在执行另一项操作，请稍后再试。')
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 1<=n<=16384:raise ValueError('请求大小不正确。')
            data=json.loads(self.rfile.read(n))
            if not isinstance(data,dict):raise ValueError('请求格式不正确。')
            result=s.action(data)
            self.send_content(json.dumps(result,ensure_ascii=False).encode())
        except (OSError,ValueError,TypeError,KeyError,check.configparser.Error,subprocess.SubprocessError) as exc:
            self.error(400,str(exc)[:600])
        finally:
            s.last=time.monotonic()
            s.lock.release()


def serve(studio,port=0):
    srv=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    srv.studio=studio
    srv.host='127.0.0.1:'+str(srv.server_port)
    return srv


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-browser',action='store_true')
    parser.add_argument('--port',type=int,default=0)
    parser.add_argument('--godot')
    parser.add_argument('--project',type=Path)
    parser.add_argument('--workspace',type=Path,default=Path.home()/'EmberForge')
    args=parser.parse_args()
    studio=Studio(args.workspace,args.godot,args.project)
    with serve(studio,args.port) as srv:
        url='http://'+srv.host+'/'
        print('Ember Forge   '+url,flush=True)
        if not args.no_browser: webbrowser.open(url)
        srv.timeout=3
        try:
            while studio.lock.locked() or time.monotonic()-studio.last<7200:
                srv.handle_request()
        except KeyboardInterrupt:pass


if __name__=='__main__':main()
