import math
import random
import tkinter as tk
from PIL import Image, ImageDraw, ImageFont, ImageTk, ImageFilter

W, H = 1280, 720
CELL_W, CELL_H = 8, 13
GLYPHS = "  .,:;irsXA253hMHGS#9B&@"
random.seed(12)

def clamp(v, a=0, b=255):
    return max(a, min(b, int(v)))

def make_eye(gaze_x, gaze_y, blink, width, height, t):
    # Build a stable, almond-shaped ASCII eye; keep the texture identical between frames.
    rng = random.Random(12)
    source = Image.new("RGB", (width, height), (3, 2, 5))
    d = ImageDraw.Draw(source)
    cx, cy = width // 2, height // 2
    sx, sy = width / 1280, height / 720
    def box(x0,y0,x1,y1):
        return (int(x0*sx),int(y0*sy),int(x1*sx),int(y1*sy))
    # Dark red atmospheric background and subtle horizontal haze.
    for y in range(height):
        v = int(5 + 9 * max(0, 1-abs(y-cy)/(height*.8)))
        d.line((0,y,width,y), fill=(v+5, max(0,v-3), v))
    for i in range(90):
        yy = rng.randrange(height)
        xx = random.randrange(width)
        ln = random.randrange(max(3,width//25), max(4,width//5))
        d.line((xx,yy,min(width,xx+ln),yy), fill=(random.randrange(18,55),3,random.randrange(5,15)), width=1)
    # Eyelid shadow and opening.
    d.ellipse(box(85,105,1195,650), fill=(10,5,10))
    open_h = 245 * max(.025, 1-blink*.97)
    eye_box = box(105, 360-open_h, 1175, 360+open_h)
    # Almond silhouette like the reference clip, not a round cartoon eye.
    def almond(y_top, y_bottom, x0=105, x1=1175):
        pts = []
        for j in range(81):
            u = j / 80
            x = x0 + (x1-x0)*u
            y = y_top + (y_bottom-y_top) * (1 - abs(2*u-1)**1.35)
            pts.append((int(x*sx), int(y*sy)))
        for j in range(80, -1, -1):
            u = j / 80
            x = x0 + (x1-x0)*u
            y = y_bottom - (y_bottom-y_top) * (1 - abs(2*u-1)**1.35)
            pts.append((int(x*sx), int(y*sy)))
        return pts
    d.polygon(almond(360-open_h, 360+open_h), fill=(104,61,57))
    # Sclera and natural warm shading.
    sclera = box(145, 360-open_h*.83, 1135, 360+open_h*.83)
    d.polygon(almond(360-open_h*.83, 360+open_h*.83, 145, 1135), fill=(150,139,132))
    for i in range(850):
        x=rng.randint(int(150*sx),min(width-1,int(1130*sx)))
        y=random.randint(max(0,int((360-open_h*.8)*sy)),min(height-1,int((360+open_h*.8)*sy)))
        if ((x-width/2)/(width*.39))**2 + ((y-height/2)/(height*.23))**2 < 1:
            col=rng.choice([(90,37,35),(112,52,48),(190,170,158),(70,27,30)])
            d.line((x,y,x+random.randint(2,12),y+random.randint(-2,2)),fill=col,width=1)
    # Iris follows the cursor.
    ix = cx + int(gaze_x * width * .075)
    iy = cy + int(gaze_y * height * .065)
    ir = int(min(width*.205, height*.36))
    d.ellipse((ix-ir,iy-ir,ix+ir,iy+ir), fill=(18,13,16), outline=(55,15,23), width=max(2,int(sx*5)))
    for i in range(1000):
        a=random.random()*math.tau
        r=rng.uniform(ir*.48,ir*.99)
        x=ix+math.cos(a)*r; y=iy+math.sin(a)*r
        length=random.uniform(ir*.015,ir*.13)
        x2=ix+math.cos(a)*(r+length); y2=iy+math.sin(a)*(r+length)
        c=random.choice([(180,172,160),(125,125,124),(100,35,43),(205,190,178),(70,20,29)])
        d.line((x,y,x2,y2),fill=c,width=random.choice([1,1,2]))
    d.ellipse((ix-ir*.53,iy-ir*.53,ix+ir*.53,iy+ir*.53), outline=(155,25,38), width=max(2,int(sx*6)))
    pr=int(ir*.48)
    d.ellipse((ix-pr,iy-pr,ix+pr,iy+pr),fill=(2,2,4),outline=(35,8,13),width=3)
    # Wet highlights.
    d.ellipse((ix-pr*.43,iy-pr*.48,ix-pr*.13,iy-pr*.18),fill=(250,246,236))
    d.ellipse((ix+pr*.36,iy+pr*.35,ix+pr*.48,iy+pr*.47),fill=(170,168,160))
    # Eyelid edges and lashes.
    d.arc(box(95,150,1185,580),180,355,fill=(45,12,17),width=max(3,int(sx*10)))
    d.arc(box(95,150,1185,580),5,175,fill=(80,25,29),width=max(2,int(sx*7)))
    for i in range(100):
        x=random.randint(int(130*sx),int(1150*sx))
        y=int((360-open_h*.8)*sy)
        d.line((x,y,x+random.randint(-5,5),y-random.randint(4,17)),fill=(15,5,8),width=1)
    # Slight blur blends the painted micro-detail before character sampling.
    source=source.filter(ImageFilter.GaussianBlur(0.35))
    cols=max(70,width//CELL_W)
    rows=max(30,height//CELL_H)
    small=source.resize((cols,rows),Image.Resampling.LANCZOS)
    font=ImageFont.truetype("consola.ttf", 11) if __import__("os").path.exists(r"C:\Windows\Fonts\consola.ttf") else ImageFont.load_default()
    result=Image.new("RGB",(cols*CELL_W,rows*CELL_H),(0,0,0))
    rd=ImageDraw.Draw(result)
    for yy in range(rows):
        for xx in range(cols):
            r,g,b=small.getpixel((xx,yy))
            lum=(r*.24+g*.65+b*.11)
            idx=min(len(GLYPHS)-1,int(lum/255*(len(GLYPHS)-1)))
            ch=GLYPHS[idx]
            if ch!=" ":
                rd.text((xx*CELL_W,yy*CELL_H-2),ch,font=font,fill=(r,g,b))
    return result

class App:
    def __init__(self, root):
        self.root=root
        root.title("Eye - Crimson")
        root.configure(bg="black")
        root.state("zoomed")
        self.label=tk.Label(root,bg="black",bd=0)
        self.label.pack(fill="both",expand=True)
        self.gx=self.gy=self.tx=self.ty=0.0
        self.blink=0.0
        self.next_blink=2.8
        self.started=__import__("time").monotonic()
        self.last=0
        root.bind("<Motion>",self.motion)
        root.bind("<Escape>",lambda e:root.destroy())
        self.frame()

    def motion(self,event):
        w=max(1,self.root.winfo_width()); h=max(1,self.root.winfo_height())
        self.tx=max(-1,min(1,(event.x-w/2)/(w*.42)))
        self.ty=max(-1,min(1,(event.y-h/2)/(h*.42)))

    def frame(self):
        import time
        now=time.monotonic(); dt=min(.08,now-self.last) if self.last else .033
        self.last=now
        self.gx+=(self.tx-self.gx)*min(1,dt*9.0)
        self.gy+=(self.ty-self.gy)*min(1,dt*9.0)
        elapsed=now-self.started
        if elapsed>self.next_blink:
            self.blink=min(1,self.blink+dt*6)
            if self.blink>=1:
                self.next_blink=elapsed+random.uniform(2.2,4.2)
        elif self.blink>0:
            self.blink=max(0,self.blink-dt*5)
        w=max(800,self.root.winfo_width()-20); h=max(450,self.root.winfo_height()-20)
        img=make_eye(self.gx,self.gy,self.blink,w,h,elapsed)
        self.photo=ImageTk.PhotoImage(img)
        self.label.configure(image=self.photo)
        # Target 30 FPS; previous 55 ms delay hard-capped the app near 18 FPS.
        elapsed_ms = (time.monotonic() - now) * 1000
        self.root.after(max(1, int(33.3 - elapsed_ms)), self.frame)

if __name__=="__main__":
    root=tk.Tk()
    App(root)
    root.mainloop()
