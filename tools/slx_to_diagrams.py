#!/usr/bin/env python3
"""
slx_to_diagrams.py  -  redraw Simulink (.slx) block diagrams WITHOUT MATLAB.

An .slx file is a zip package. Inside, simulink/systems/*.xml stores every block
(type, name, position, parameters) and every signal line (source, destination,
route points). This script reads that XML and redraws each system and subsystem
as PNG and SVG, and writes a Markdown overview of the model.

Usage:   python slx_to_diagrams.py  path/to/model.slx  output_folder
Needs:   Python 3.8+, matplotlib      (pip install matplotlib)

Limits (honest): this is a re-drawing, not an official Simulink screenshot.
Block icons are simplified, and wire routing near some ports is approximate.
It does not simulate anything. The .slx file is only read, never modified.
"""
import os,re,sys,html,zipfile
import xml.etree.ElementTree as ET
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Polygon,Circle,FancyBboxPatch
import os,re,json,html,zipfile
import xml.etree.ElementTree as ET
def load_model(path):
    zf=zipfile.ZipFile(path)
    def parse_system(ref):
        t=ET.fromstring(zf.read('simulink/systems/'+ref+'.xml'))
        blocks={};lines=[]
        for b in t.findall('Block'):
            d={'type':b.get('BlockType'),'name':b.get('Name'),'sid':b.get('SID'),'params':{},'pc':{}}
            for p in b.findall('P'): d['params'][p.get('Name')]=p.text or ''
            pc=b.find('PortCounts')
            if pc is not None: d['pc']={k:int(v) for k,v in pc.attrib.items()}
            pos=d['params'].get('Position')
            d['pos']=[float(x) for x in re.findall(r'-?\d+\.?\d*',pos)] if pos else None
            sy=b.find('System')
            if sy is not None: d['sysref']=sy.get('Ref')
            # mask / other children: capture InstanceData for blocks like StateSpace? generic: nested P
            blocks[d['sid']]=d
        def walk(el):
            pts=[]
            pp=el.find("P[@Name='Points']")
            pts=[[float(x) for x in re.findall(r'-?\d+\.?\d*',seg)] for seg in pp.text.split(';')] if pp is not None and pp.text else []
            dst=el.find("P[@Name='Dst']")
            out={'pts':pts,'dst':dst.text if dst is not None else None,'br':[walk(b) for b in el.findall('Branch')]}
            return out
        for l in t.findall('Line'):
            src=l.find("P[@Name='Src']")
            n=walk(l); n['src']=src.text if src is not None else None
            lines.append(n)
        return {'ref':ref,'blocks':blocks,'lines':lines,'params':{p.get('Name'):p.text for p in t.findall('P')}}
    systems={}
    def rec(ref):
        if ref in systems: return
        systems[ref]=parse_system(ref)
        for b in systems[ref]['blocks'].values():
            if 'sysref' in b: rec(b['sysref'])
    rec('system_root')
    return systems

OUT1={'Inport','Constant','Step','RandomNumber','Reference_src'}
def counts(b):
    pc=b['pc']; t=b['type']
    if t=='Inport': return 0,1
    if t=='Outport': return 1,0
    if t in('Constant','Step','RandomNumber'): return 0,1
    if t in('Scope','ToWorkspace'): return pc.get('in',1),0
    return pc.get('in',1),pc.get('out',1)
def port_pos(b,kind,idx,N=None):
    L,T,R,B=b['pos']; i,o=counts(b)
    n=i if kind=='in' else o
    if N: n=N
    n=max(n,1)
    y=T+(B-T)*(idx-0.5)/n
    x=L if kind=='in' else R
    return x,y
def trace_lines(sy):
    """yield polylines (list of points) from each src to each dst; last waypoint then final leg to port"""
    B=sy['blocks']; res=[]
    def walk(node,start,path,src):
        x,y=start; pts=list(path)
        for dx,dy in node['pts']:
            x+=dx;y+=dy;pts.append((x,y))
        if node['dst']:
            did,dp=node['dst'].split('#'); k,idx=dp.split(':'); db=B.get(did)
            if db and db['pos']:
                px,py=port_pos(db,k,int(idx))
                res.append({'src':src,'dst':node['dst'],'pts':pts,'port':(px,py),'last':(x,y)})
        for br in node['br']: walk(br,(x,y),pts,src)
    for l in sy['lines']:
        if not l['src']: continue
        sid,p=l['src'].split('#'); sb=B.get(sid)
        if not sb or not sb['pos']: continue
        k,idx=p.split(':'); sx,sy_=port_pos(sb,k,int(idx))
        walk(l,(sx,sy_),[(sx,sy_)],l['src'])
    return res


def clean(s): 
    return html.unescape(s or '').replace('\\n',' ').strip()
def fmt_param(b,key,default=''):
    return clean(b['params'].get(key,default))
def system_names(S):
    names={'system_root':'Top level'}; parent={'system_root':None}
    def rec(ref,path):
        for b in S[ref]['blocks'].values():
            if 'sysref' in b:
                p=path+'/'+b['name']; names[b['sysref']]=p; rec(b['sysref'],p)
    rec('system_root','')
    names['system_root']='(top level)'
    return names

def sub_ports(S,b):
    """names of inner inports/outports of a subsystem for labelling"""
    if 'sysref' not in b: return [],[]
    ins=[];outs=[]
    items=sorted(S[b['sysref']]['blocks'].values(),key=lambda x:int(x['params'].get('Port','1')))
    for x in items:
        if x['type']=='Inport': ins.append(x['name'])
        if x['type']=='Outport': outs.append(x['name'])
    return ins,outs

def draw_block(ax,S,b,fs):
    L,T,R,B=b['pos']; t=b['type']; w=R-L; h=B-T
    ec='black'; lw=1.0
    label=None
    def rect(fc='white',z=2):
        ax.add_patch(Rectangle((L,T),w,h,fc=fc,ec=ec,lw=lw,zorder=z))
    def txt(s,x=None,y=None,size=None,color='black',ha='center',va='center',z=5,**k):
        ax.text((L+R)/2 if x is None else x,(T+B)/2 if y is None else y,s,fontsize=size or fs,color=color,ha=ha,va=va,zorder=z,**k)
    P=b['params']
    if t=='SubSystem':
        rect('white')
        ins,outs=sub_ports(S,b)
        for i,n in enumerate(ins):
            y=T+h*(i+0.5)/max(len(ins),1); txt(n,L+3,y,fs*0.85,ha='left')
        for i,n in enumerate(outs):
            y=T+h*(i+0.5)/max(len(outs),1); txt(n,R-3,y,fs*0.85,ha='right')
    elif t in('Inport','Outport'):
        ax.add_patch(FancyBboxPatch((L,T),w,h,boxstyle='round,pad=0,rounding_size=3',fc='white',ec=ec,lw=lw,zorder=2))
        txt(P.get('Port','1'),size=fs)
    elif t=='Sum':
        shape=P.get('IconShape','round'); signs=P.get('Inputs','++').replace('|','')
        if shape=='rectangular':
            rect(); 
            ins=counts(b)[0]
            for i,sg in enumerate(signs[:ins]):
                y=T+h*(i+0.5)/ins; txt(sg.replace('-','−'),L+4,y,fs,ha='left')
        else:
            cx,cy=(L+R)/2,(T+B)/2
            ax.add_patch(Circle((cx,cy),min(w,h)/2,fc='white',ec=ec,lw=lw,zorder=2))
            ins=counts(b)[0]
            for i,sg in enumerate(signs[:ins]):
                y=T+h*(i+0.5)/ins; ax.text(L-2,y-1,sg.replace('-','−'),fontsize=fs*0.8,ha='right',va='center',zorder=6,color='#333333')
    elif t=='Product':
        rect(); ops=P.get('Inputs','2'); txt('×' if re.fullmatch(r'\d+|\*+',ops) else ops.replace('/','÷'),size=fs*1.5)
    elif t=='Gain':
        ax.add_patch(Polygon([(L,T),(L,B),(R,(T+B)/2)],fc='white',ec=ec,lw=lw,zorder=2))
        g=clean(P.get('Gain','1')); txt(g if len(g)<9 else '-K-',x=L+w*0.35,size=fs)
    elif t=='Integrator':
        rect(); txt('1/s',size=fs*1.1)
    elif t=='Constant':
        rect(); v=clean(P.get('Value','1')); txt(v if len(v)<14 else v[:12]+'…',size=fs)
    elif t=='Step':
        rect()
        # step icon
        x0,x1=L+w*0.2,L+w*0.8; ym=T+h*0.7; yh=T+h*0.3
        ax.plot([x0,(x0+x1)/2,(x0+x1)/2,x1],[ym,ym,yh,yh],color='black',lw=1.0,zorder=5)
    elif t=='Scope':
        rect('white')
        ax.add_patch(Rectangle((L+w*0.18,T+h*0.2),w*0.64,h*0.6,fc='#222222',ec='#555555',lw=0.8,zorder=3))
        ax.plot([L+w*0.25,L+w*0.45,L+w*0.55,L+w*0.75],[T+h*0.62,T+h*0.62,T+h*0.38,T+h*0.38],color='#ffd54f',lw=0.9,zorder=4)
    elif t in('Mux','Demux'):
        ax.add_patch(Rectangle((L,T),max(w,4),h,fc='black',ec='black',lw=lw,zorder=2))
    elif t=='Trigonometry':
        rect(); txt(P.get('Operator','sin'),size=fs)
    elif t=='StateSpace':
        rect(); txt('ẋ = Ax + Bu\ny = Cx + Du',size=fs*0.8)
    elif t=='ToWorkspace':
        rect(); txt('out.'+P.get('VariableName','simout') if True else '',size=fs*0.85)
    elif t=='Reference':
        rect(); src=P.get('SourceBlock','') or ''; short=src.split('/')[-1] if src else 'ref'
        txt(clean(short).replace('Band-Limited White Noise','Band-Limited\nWhite Noise'),size=fs*0.75)
    elif t=='DiscreteFir':
        rect(); txt('FIR\n'+('' if len(P.get('Coefficients',''))>16 else P.get('Coefficients','')),size=fs*0.8)
    elif t=='ZeroOrderHold':
        rect(); txt('ZOH',size=fs)
    elif t=='UnitDelay':
        rect(); txt('1/z',size=fs*1.1)
    elif t=='RandomNumber':
        rect(); txt('rand',size=fs)
    elif t=='ManualSwitch':
        rect(); txt('switch',size=fs*0.8)
    elif t=='Math':
        rect(); txt(P.get('Operator','exp'),size=fs)
    elif t=='RealImagToComplex':
        rect(); txt('Re,Im\n→C',size=fs*0.8)
    elif t=='ComplexToMagnitudeAngle':
        rect(); txt('C→|u|,∠u',size=fs*0.75)
    else:
        rect(); txt(t,size=fs*0.8)
    # name below
    if P.get('ShowName','on')!='off' and t not in('Inport','Outport') or t in('Inport','Outport'):
        nm=clean(b['name']).replace('\\n','\n')
        ax.text((L+R)/2,B+3,nm,fontsize=fs*0.9,ha='center',va='top',zorder=5,color='black')

def draw_system(S,ref,title,outpath,scale=1.0):
    sy=S[ref]; B=sy['blocks']
    blocks=[b for b in B.values() if b['pos']]
    if not blocks: return None
    xs=[];ys=[]
    from geom import trace_lines
    lines=trace_lines(sy)
    for b in blocks: xs+= [b['pos'][0],b['pos'][2]]; ys+=[b['pos'][1],b['pos'][3]+14]
    # line points
    segs=[]
    for r in lines:
        pts=list(r['pts']); lx,ly=pts[-1]; px,py=r['port']
        if abs(ly-py)>0.6: pts.append((lx,py))
        pts.append((px,py)); segs.append((pts,r))
        for x,y in pts: xs.append(x); ys.append(y)
    pad=25
    x0,x1,y0,y1=min(xs)-pad,max(xs)+pad,min(ys)-pad-18,max(ys)+pad
    W=x1-x0; H=y1-y0
    dpi=110; fs=8
    fig=plt.figure(figsize=(max(W*scale/100,3),max(H*scale/100,2)),dpi=dpi)
    ax=fig.add_axes([0,0,1,0.96]); ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); ax.axis('off')
    fig.patch.set_facecolor('white')
    # lines
    seen_junc=set()
    for pts,r in segs:
        xs_=[p[0] for p in pts]; ys_=[p[1] for p in pts]
        ax.plot(xs_,ys_,color='black',lw=1.0,zorder=1,solid_joinstyle='miter')
        # arrow head at end
        ex,ey=pts[-1]; px,py=pts[-2]
        import math
        d=math.hypot(ex-px,ey-py) or 1; ux,uy=(ex-px)/d,(ey-py)/d; a=6
        ax.add_patch(Polygon([(ex,ey),(ex-ux*a-uy*2.6,ey-uy*a+ux*2.6),(ex-ux*a+uy*2.6,ey-uy*a-ux*2.6)],fc='black',ec='black',zorder=3))
    # junction dots: where a source line splits
    def walk(node,start):
        x,y=start
        for dx,dy in node['pts']: x+=dx;y+=dy
        kids=node['br']
        if len(kids)>=2 or (kids and node['dst']): ax.plot([x],[y],'o',color='black',ms=3.2,zorder=3)
        for k in kids: walk(k,(x,y))
    for l in sy['lines']:
        if not l['src']: continue
        sid,p=l['src'].split('#'); sb=B.get(sid)
        if not sb or not sb['pos']: continue
        k,idx=p.split(':'); walk(l,port_pos(sb,k,int(idx)))
    for b in blocks: draw_block(ax,S,b,fs)
    fig.text(0.01,0.985,title,fontsize=10,fontweight='bold',va='top',ha='left')
    fig.savefig(outpath+'.png',dpi=dpi); fig.savefig(outpath+'.svg'); plt.close(fig)
    return outpath


KEY=('Gain','Value','Inputs','Operator','Time','InitialValue','FinalValue','A','B','C','D','Coefficients','Variance','SampleTime','VariableName','Multiplication')
def overview_md(S,names,model):
    L=[f'# {model}: model overview\n','Generated automatically from the .slx file by `slx_to_diagrams.py`.\n']
    for ref,nm in names.items():
        sy=S[ref]; L.append(f'\n## {nm}\n'); L.append('| Block | Type | Key parameters |'); L.append('|---|---|---|')
        for b in sorted(sy['blocks'].values(),key=lambda x:(x['pos'] or [0,0])[0]):
            if b['type'] in('Inport','Outport'): continue
            kp=', '.join(f"{k} = {clean(v)[:40]}" for k,v in b['params'].items() if k in KEY and v)
            L.append(f"| {clean(b['name'])} | {b['type']} | {kp} |")
    return '\n'.join(L)+'\n'
def main():
    if len(sys.argv)<3: print(__doc__); sys.exit(1)
    path,out=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True)
    model=os.path.splitext(os.path.basename(path))[0]
    S=load_model(path); names=system_names(S)
    for ref,nm in names.items():
        fn=re.sub(r'[^A-Za-z0-9]+','_',nm.strip('/()')).strip('_') or 'top'
        draw_system(S,ref,f'{model}  |  {nm}',os.path.join(out,fn)); print('drew',nm)
    open(os.path.join(out,'overview.md'),'w',encoding='utf-8').write(overview_md(S,names,model))
if __name__=='__main__': main()
