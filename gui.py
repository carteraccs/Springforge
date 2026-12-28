import tkinter as tk
from tkinter import ttk,messagebox,simpledialog,filedialog
import base64,subprocess,concurrent.futures,queue,math,logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
from editor import inventory,swap,create_folder,rename_folder,folder_swap,alphabetical,get,app,folder,widget,validate
from workflow import snapshot,preview,apply,STORE,load_record
from layout import ROOT,digest

BG='#10131b'; PANEL='#1c2230'; FG='#f4f6fa'; MUTED='#a3afc2'; ACC='#80aaff'
class App:
 def __init__(self,root):
    self.root=root; self.base=self.data=self.uid=None; self.page=1; self.selected=[]; self.drag=None; self.undo=[]; self.redo=[]; self.images={}; self.pending=set(); self.results=queue.Queue(); self.pool=concurrent.futures.ThreadPoolExecutor(max_workers=1); self.generation=0; self.hits=[]
    root.title('SpringForge');root.geometry('1000x780');root.minsize(780,650);root.configure(bg=BG)
    style=ttk.Style();style.theme_use('clam');style.configure('TButton',padding=7,background=PANEL,foreground=FG);style.map('TButton',background=[('active','#38465d')]);style.configure('TFrame',background=BG);style.configure('TLabel',background=BG,foreground=FG)
    top=ttk.Frame(root,padding=12);top.pack(fill='x');ttk.Label(top,text='SpringForge',font=('Sans',19,'bold')).pack(side='left');ttk.Button(top,text='Read iPhone',command=lambda:self.run(self.load)).pack(side='right');ttk.Button(top,text='Apply preview',command=lambda:self.run(self.apply)).pack(side='right',padx=6)
    body=ttk.Frame(root,padding=8);body.pack(fill='both',expand=True);left=ttk.Frame(body);left.pack(side='left',fill='both',expand=True);side=ttk.Frame(body,padding=14);side.pack(side='right',fill='y')
    self.canvas=tk.Canvas(left,bg=BG,highlightthickness=0);self.canvas.pack(fill='both',expand=True);self.canvas.bind('<Configure>',lambda e:self.render());self.canvas.bind('<ButtonPress-1>',self.press);self.canvas.bind('<ButtonRelease-1>',self.release);self.canvas.bind('<Double-Button-1>',self.double);self.canvas.bind('<MouseWheel>',lambda e:self.nav(-1 if e.delta>0 else 1));self.canvas.bind('<Button-4>',lambda e:self.nav(-1));self.canvas.bind('<Button-5>',lambda e:self.nav(1))
    nav=ttk.Frame(left);nav.pack(fill='x');ttk.Button(nav,text='Previous',command=lambda:self.nav(-1)).pack(side='left');self.page_label=ttk.Label(nav,text='No device');self.page_label.pack(side='left',expand=True);ttk.Button(nav,text='Next',command=lambda:self.nav(1)).pack(side='right')
    self.info=tk.StringVar(value='Connect your iPhone');ttk.Label(side,textvariable=self.info,wraplength=230).pack(fill='x',pady=(0,15));
    for name,fn in [('Undo',self.do_undo),('Redo',self.do_redo),('Swap selected',self.swap_selected),('Move selected to page…',self.move_page),('Create folder',self.make_folder),('Open / edit folder',self.open_folder),('Sort apps A–Z',self.sort),('Load AI preview',self.load_preview),('Save preview',self.save),('Retry missing icons',self.retry_icons),('Reset preview',self.reset),('Restore backup',self.restore)]:ttk.Button(side,text=name,command=lambda f=fn:self.run(f)).pack(fill='x',pady=3)
    ttk.Label(side,text='Drag to swap. Ctrl-click to select multiple apps. Double-click folders.\n\nWidgets use metadata previews; dock is read-only.',wraplength=230).pack(pady=12)
    self.status=tk.StringVar(value='Ready');ttk.Label(root,textvariable=self.status,padding=10).pack(fill='x');root.bind('<Control-z>',lambda e:self.run(self.do_undo));root.bind('<Control-y>',lambda e:self.run(self.do_redo));root.protocol('WM_DELETE_WINDOW',self.close);root.after(100,self.poll);root.after(150,lambda:self.run(self.load))
 def close(self):self.pool.shutdown(wait=False,cancel_futures=True);self.root.destroy()
 def run(self,fn):
    try:fn()
    except Exception as e:messagebox.showerror('Unable to complete',str(e))
 def load(self):
    self.uid,self.base=snapshot();self.data=self.base;self.page=1;self.selected=[];self.undo=[];self.redo=[];self.generation+=1;self.images={};self.pending=set();self.render()
 def change(self,data):
    validate(self.base,data)
    if data!=self.data:self.undo.append(self.data);self.data=data;self.redo.clear()
    self.selected=[];self.render()
 def do_undo(self):
    if self.undo:self.redo.append(self.data);self.data=self.undo.pop();self.selected=[];self.render()
 def do_redo(self):
    if self.redo:self.undo.append(self.data);self.data=self.redo.pop();self.selected=[];self.render()
 def nav(self,d):
    if self.data:self.page=max(1,min(len(self.data)-1,self.page+d));self.render()
 def request_icon(self,bid):
    if bid in self.images or bid in self.pending:return
    self.pending.add(bid);g=self.generation
    def work():
        try:
            raw=subprocess.check_output([str(ROOT/'bridge'),'icon',bid],timeout=25,stderr=subprocess.PIPE)
            if not raw.startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError('Bridge did not return PNG data')
            self.results.put((g,bid,raw))
        except Exception as exc:
            logging.warning('Icon fetch failed for %s: %s',bid,exc)
            self.results.put((g,bid,None))
    self.pool.submit(work)
 def poll(self):
    updated=False
    while True:
        try:g,bid,raw=self.results.get_nowait()
        except queue.Empty:break
        if g!=self.generation:continue
        self.pending.discard(bid);self.images[bid]=None
        if raw:
            try:
                image=tk.PhotoImage(master=self.root,data=base64.b64encode(raw).decode("ascii"),format="png");factor=max(1,math.ceil(max(image.width(),image.height())/52));self.images[bid]=image.subsample(factor,factor)
            except tk.TclError as exc:logging.warning("Icon decode failed for %s: %s",bid,exc)
        updated=True
    if updated:self.render()
    self.root.after(100,self.poll)
 def retry_icons(self):
    self.images={k:v for k,v in self.images.items() if v is not None};self.render()
 def render(self):
    c=self.canvas;c.delete('all');self.hits=[]
    if self.data is None:return
    self.page=max(1,min(len(self.data)-1,self.page))
    w,h=c.winfo_width(),c.winfo_height();pw=min(365,w-30);ph=h-20;x=(w-pw)/2;y=10
    c.create_rectangle(x,y,x+pw,y+ph,fill='#29354d',outline='#6a7890',width=2);c.create_text(w/2,y+19,text='HOME SCREEN',fill=FG,font=('Sans',10,'bold'))
    records=self.data[self.page];cols=4;rows=max(6,math.ceil(len(records)/cols));cellw=pw/cols;cellh=max(30,(ph-120)/rows)
    for s,item in enumerate(records):
        pos=(self.page,s);cx=x+(s%cols+.5)*cellw;cy=y+45+(s//cols+.5)*cellh;self.tile(item,cx,cy,min(52,cellh-16),pos);self.hits.append((cx-cellw/2,cy-cellh/2,cx+cellw/2,cy+cellh/2,pos))
    dock=self.data[0];c.create_rectangle(x+8,y+ph-71,x+pw-8,y+ph-8,fill='#48546b',outline='');
    for s,item in enumerate(dock):self.tile(item,x+(s+.5)*pw/max(4,len(dock)),y+ph-39,40,None)
    self.page_label.configure(text=f'Page {self.page} of {len(self.data)-1}');self.status.set('Live layout' if self.data==self.base else 'Preview only • phone unchanged');self.info.set(f'{len(self.selected)} selected · {len(records)} items on page\n'+('Unsaved changes' if self.data!=self.base else 'Synced with iPhone'))
 def tile(self,item,x,y,size,pos):
    c=self.canvas;name=str(item.get('displayName',item.get('displayIdentifier','Widget' if widget(item) else 'Unknown'))) if isinstance(item,dict) else str(item);bid=item.get('displayIdentifier') if app(item) else None
    if pos in self.selected:c.create_rectangle(x-size/2-5,y-size/2-5,x+size/2+5,y+size/2+15,outline=ACC,width=2)
    if bid:self.request_icon(bid)
    image=self.images.get(bid)
    if image:c.create_image(x,y-5,image=image)
    else:
        c.create_rectangle(x-size/2,y-size/2-5,x+size/2,y+size/2-5,fill='#63728d' if folder(item) else '#435675',outline='');c.create_text(x,y-5,text='▦' if folder(item) else 'W' if widget(item) else name[:2].upper(),fill=FG,font=('Sans',14,'bold'))
    c.create_text(x,y+size/2+5,text=name[:13],fill=FG,font=('Sans',8))
 def hit(self,e):return next((p for a,b,c,d,p in self.hits if a<=e.x<=c and b<=e.y<=d),None)
 def press(self,e):self.drag=self.hit(e);self.drag_origin=(e.x,e.y)
 def release(self,e):
    p=self.hit(e);a=self.drag;self.drag=None
    if a and p and a!=p:self.run(lambda:self.change(swap(self.data,*a,*p)));return
    if p:
        if e.state&4:self.selected.remove(p) if p in self.selected else self.selected.append(p)
        else:self.selected=[p]
        self.render()
    elif a and abs(e.x-self.drag_origin[0])>60:self.nav(1 if e.x<self.drag_origin[0] else -1)
 def double(self,e):
    p=self.hit(e)
    if p and folder(get(self.data,*p)):self.selected=[p];self.run(self.open_folder)
 def swap_selected(self):
    a,b=self.selected;self.change(swap(self.data,*a,*b))
 def move_page(self):
    if len(self.selected)!=1:raise ValueError('Select one item')
    p=simpledialog.askinteger('Destination','Page number',minvalue=1,maxvalue=len(self.data)-1)
    if p is None:return
    s=simpledialog.askinteger('Destination','Swap with slot (1-based)',minvalue=1,maxvalue=len(self.data[p]))
    if s is not None:self.change(swap(self.data,*self.selected[0],p,s-1))
 def make_folder(self):
    templates=[i for i in inventory(self.data) if i['type']=='folder'];name=simpledialog.askstring('New folder','Name')
    if name is None:return
    if not templates:raise ValueError('Create one folder on your phone first as a template')
    t=templates[0];self.change(create_folder(self.data,name,self.selected,(t['page'],t['slot'])))
 def open_folder(self):
    if len(self.selected)!=1:raise ValueError('Select one folder')
    pos=self.selected[0];f=get(self.data,*pos)
    if not folder(f):raise ValueError('Not a folder')
    win=tk.Toplevel(self.root);win.title(f.get('displayName','Folder'));win.geometry('420x450');lst=tk.Listbox(win,selectmode='extended');lst.pack(fill='both',expand=True);coords=[]
    def refresh():
        lst.delete(0,'end');coords.clear()
        for p,page in enumerate(get(self.data,*pos)['iconLists']):
            for s,item in enumerate(page):coords.append((p,s));lst.insert('end',f'{p+1}.{s+1}  '+str(item.get('displayName',item.get('displayIdentifier','Unknown'))) if isinstance(item,dict) else str(item))
    def rename():
        n=simpledialog.askstring('Rename','New name',parent=win)
        if n:self.change(rename_folder(self.data,*pos,n));win.title(n)
    def rearrange():
        a,b=lst.curselection();self.change(folder_swap(self.data,*pos,coords[a],coords[b]));refresh()
    ttk.Button(win,text='Rename',command=lambda:self.run(rename)).pack(fill='x');ttk.Button(win,text='Swap two selected items',command=lambda:self.run(rearrange)).pack(fill='x');refresh();win.transient(self.root);win.grab_set()
 def sort(self):self.change(alphabetical(self.data))
 def reset(self):self.change(self.base)
 def save(self):
    path=preview(self.base,self.data,self.uid);self.status.set(str(path));return path
 def load_preview(self):
    path=filedialog.askopenfilename(initialdir=STORE,filetypes=[('Preview','preview-*.plist')]);
    if path:
        r=load_record(path)
        if r['device']!=self.uid or r['base']!=digest(self.base):raise ValueError('Preview is for a different device or stale layout')
        self.change(r['layout'])
 def apply(self):
    path=self.save()
    if messagebox.askyesno('Confirm','Write preview to iPhone? A backup is saved first.'):
        backup=apply(path);self.load();messagebox.showinfo('Verified',str(backup))
 def restore(self):
    path=filedialog.askopenfilename(initialdir=STORE,filetypes=[('Backup','backup-*.plist')]);
    if path and messagebox.askyesno('Restore','Restore this layout? Current layout will be backed up.'):
        apply(path,restore=True);self.load()
if __name__=='__main__':
 root=tk.Tk();App(root);root.mainloop()
