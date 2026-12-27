import tkinter as tk
from tkinter import ttk, filedialog
from pathlib import Path
import json, time, io
import pygame
from mutagen import File
from PIL import Image, ImageTk, ImageDraw, ImageFont
pygame.mixer.init()
root=tk.Tk(); root.title("MP3 Player"); root.geometry("1000x680"); root.minsize(700,480)
BG="#202020"; FG="#ffffff"; MUT="#b8b8b8"; ACC="#69a9ff"
root.configure(bg=BG)
songs=[]; current=None; duration=0; offset=0; started=0; playing=False; image=None
store=Path.home()/".mp3player_playlist.json"
def fmt(x): return f"{int(max(0,x))//60}:{int(max(0,x))%60:02}"
def save(): store.write_text(json.dumps(songs,ensure_ascii=False),encoding="utf8")
def btn(parent,text,cmd,size=13):
 b=tk.Button(parent,text=text,command=cmd,bg=BG,fg=FG,activebackground="#383838",activeforeground=FG,bd=0,font=("Segoe UI Symbol",size),cursor="hand2",padx=12,pady=8)
 return b
def add():
 for p in filedialog.askopenfilenames(filetypes=[("Аудио","*.mp3 *.wav *.ogg *.flac"),("Все файлы","*.*")]):
  if p not in songs: songs.append(p)
 save()
def library():
 w=tk.Toplevel(root); w.title("Музыка"); w.geometry("600x450"); w.configure(bg=BG)
 tk.Label(w,text="Загруженная музыка",font=("Segoe UI",22),bg=BG,fg=FG).pack(anchor="w",padx=25,pady=20)
 lst=tk.Listbox(w,bg="#292929",fg=FG,selectbackground="#3d608c",font=("Segoe UI",12),selectmode="extended",bd=0)
 lst.pack(fill="both",expand=True,padx=25)
 def refresh():
  lst.delete(0,tk.END)
  for s in songs: lst.insert(tk.END,Path(s).name)
 def remove():
  for i in reversed(lst.curselection()): songs.pop(i)
  save(); refresh()
 def play(e):
  sel=lst.curselection()
  if sel: load(songs[sel[0]]); w.destroy()
 lst.bind("<Double-1>",play); refresh()
 btn(w,"Удалить выбранные из списка",remove).pack(pady=12)
def pos(): return min(duration,offset+(time.monotonic()-started if playing else 0))
def seek(v):
 global offset,started,playing
 if not current: return
 v=max(0,min(float(v),max(0,duration-.1)))
 try:
  pygame.mixer.music.load(current); pygame.mixer.music.play(start=v); offset=v; started=time.monotonic(); playing=True; playbtn.config(text="Ⅱ")
 except Exception as e:
  from tkinter import messagebox
  messagebox.showerror("Перемотка",str(e))
def toggle():
 global playing,offset,started
 if not current: return
 if playing: offset=pos(); pygame.mixer.music.pause(); playing=False
 else: pygame.mixer.music.unpause(); started=time.monotonic(); playing=True
 playbtn.config(text="Ⅱ" if playing else "▶")
def draw_note(im):
 d=ImageDraw.Draw(im); s=im.width; c="#d6d6d6"; w=max(4,s//28)
 d.line([(s*.55,s*.30),(s*.55,s*.64)],fill=c,width=w)
 d.line([(s*.55,s*.30),(s*.72,s*.25)],fill=c,width=w)
 d.line([(s*.72,s*.25),(s*.72,s*.57)],fill=c,width=w)
 d.line([(s*.55,s*.32),(s*.72,s*.27)],fill=c,width=w)
 d.ellipse((s*.40,s*.59,s*.55,s*.68),fill=c); d.ellipse((s*.57,s*.52,s*.72,s*.61),fill=c)
def render():
 global image
 size=max(180,min(460,area.winfo_width()-10,area.winfo_height()-10))
 im=Image.new("RGB",(size,size),"#414141")
 if current:
  try:
   m=File(current); raw=None
   if m and m.tags:
    for k,v in m.tags.items():
     if hasattr(v,"data"): raw=v.data; break
     if str(k).lower()=="metadata_block_picture":
      import base64
      from mutagen.flac import Picture
      raw=Picture(base64.b64decode(v[0])).data
   if raw:
    im=Image.open(io.BytesIO(raw)).convert("RGB"); im.thumbnail((size,size),Image.Resampling.LANCZOS)
    canvas=Image.new("RGB",(size,size),"#414141"); canvas.paste(im,((size-im.width)//2,(size-im.height)//2)); im=canvas
   else: draw_note(im)
  except Exception: draw_note(im)
 else: draw_note(im)
 image=ImageTk.PhotoImage(im); art.config(image=image)
def load(p):
 global current,duration
 try:
  m=File(p); duration=m.info.length if m else 0; name=Path(p).stem; artist=""
  if m and m.tags:
   for k in ("TIT2","title"):
    if k in m.tags: name=str(m.tags[k]); break
   for k in ("TPE1","artist"):
    if k in m.tags: artist=str(m.tags[k]); break
  current=p; title.config(text=name); sub.config(text=(artist+"  ·  " if artist else "")+fmt(duration)); seekbar.config(to=max(1,duration)); render(); seek(0)
 except Exception as e:
  from tkinter import messagebox
  messagebox.showerror("Файл",str(e))
def click(e):
 if current: seek(duration*max(0,min(1,e.x/seekbar.winfo_width())))
 return "break"
def tick():
 if current:
  v=pos(); seekbar.set(v); elapsed.config(text=fmt(v)); total.config(text=fmt(duration))
  if playing and not pygame.mixer.music.get_busy(): stop()
 root.after(200,tick)
def stop():
 global playing,current,duration,offset
 pygame.mixer.music.stop(); playing=False; current=None; duration=offset=0; title.config(text="Выберите трек"); sub.config(text=""); playbtn.config(text="▶"); render()
menu=tk.Menu(root); mm=tk.Menu(menu,tearoff=0); mm.add_command(label="Загруженная музыка",command=library); menu.add_cascade(label="Музыка",menu=mm)
fm=tk.Menu(menu,tearoff=0); fm.add_command(label="Загрузить трек",command=add); fm.add_command(label="Выбрать треки для удаления",command=library); menu.add_cascade(label="Файл",menu=fm); root.config(menu=menu)
top=tk.Frame(root,bg=BG); top.pack(fill="both",expand=True,padx=40,pady=28); top.grid_columnconfigure(0,weight=1); top.grid_columnconfigure(1,weight=1); top.grid_rowconfigure(0,weight=1)
area=tk.Frame(top,bg=BG); area.grid(row=0,column=0,sticky="nsew"); art=tk.Label(area,bg=BG); art.place(relx=.5,rely=.5,anchor="center")
pending=None
def resized(e):
 global pending
 if pending: root.after_cancel(pending)
 pending=root.after(150,render)
area.bind("<Configure>",resized)
details=tk.Frame(top,bg=BG); details.grid(row=0,column=1,sticky="nsew",padx=36)
title=tk.Label(details,text="Выберите трек",bg=BG,fg=FG,font=("Segoe UI",26,"bold"),justify="left",wraplength=380); title.pack(anchor="nw",pady=(25,10))
sub=tk.Label(details,text="",bg=BG,fg=MUT,font=("Segoe UI",13)); sub.pack(anchor="nw")
bottom=tk.Frame(root,bg=BG); bottom.pack(fill="x",padx=40,pady=(0,28))
style=ttk.Style(); style.theme_use("clam"); style.configure("Horizontal.TScale",background=BG,troughcolor="#555555",sliderlength=12,sliderthickness=12,borderwidth=0)
seekbar=ttk.Scale(bottom,from_=0,to=1,orient="horizontal"); seekbar.pack(fill="x"); seekbar.bind("<Button-1>",click)
times=tk.Frame(bottom,bg=BG); times.pack(fill="x",pady=4); elapsed=tk.Label(times,text="0:00",bg=BG,fg=MUT); elapsed.pack(side="left"); total=tk.Label(times,text="0:00",bg=BG,fg=MUT); total.pack(side="right")
controls=tk.Frame(bottom,bg=BG); controls.pack(pady=10)
btn(controls,"↶ 10",lambda:seek(pos()-10),16).pack(side="left",padx=14)
playbtn=btn(controls,"▶",toggle,25); playbtn.pack(side="left",padx=20)
btn(controls,"10 ↷",lambda:seek(pos()+10),16).pack(side="left",padx=14)
try: songs=json.loads(store.read_text(encoding="utf8"))
except Exception: pass
root.after(200,tick); root.mainloop()
