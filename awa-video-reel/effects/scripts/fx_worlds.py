# The big scene changes (loaded by fx.py into its globals): black-hole, clone-tunnel, glass-break.
# Made by Claude Opus 5.6 for awa-video-reel. MIT licence, like the rest of this folder.
# Everything sizes itself from the speaker's face, so it works in any shape. The face always stays clean.
# The two space scenes are drawn on the graphics card through moderngl. Without one, they fall back to the spotlight look.

W_ORANGE, W_VIOLET, W_CYAN, W_PINK = (np.float32(v) for v in ((1., .50, .22), (.48, .37, .99), (.25, .78, 1.), (1., .28, .78)))
_w_sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
_w_add = lambda d, x: 1 - (1 - np.clip(d, 0, 1)) * (1 - np.clip(x, 0, 1))

_W_VS = '#version 330\nin vec2 p;out vec2 uv;void main(){uv=p;gl_Position=vec4(p,0,1);}'
_W_HEAD = '''#version 330
in vec2 uv;layout(location=0)out vec4 A;layout(location=1)out vec4 B;uniform float t,zoom,roll,inc,az;uniform vec2 c;uniform float asp;
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=p*2.03+7.1;a*=.5;}return s;}
'''
# light bent round a black hole (ray by ray), with a spinning disk of hot gas. B is the part of the disk in front of the speaker
_W_HOLE = _W_HEAD + '''
uniform vec3 hot;
vec3 stars(vec3 d){vec3 c=vec3(0);for(int k=0;k<3;k++){vec3 q=d*(60.+70.*float(k));vec3 i=floor(q);float h=h31(i+float(k)*17.);if(h>.982){vec3 o=fract(q)-.5;c+=exp(-dot(o,o)*38.)*mix(vec3(.6,.75,1.),vec3(1.,.8,.6),fract(h*91.))*(h-.982)*70.;}}
 float n=fbm(d*2.4+3.),m=fbm(d*5.+9.);return c+vec3(.30,.12,.62)*pow(n,3.)*1.25+hot*pow(m,5.)*1.3;}
vec4 disk(vec3 p,vec3 dir){float r=length(p),a=atan(p.z,p.x),w=t*2.4*pow(3./r,1.5),ca=cos(a+w),sa=sin(a+w);
 float n=fbm(vec3(ca*2.2*sqrt(r),sa*2.2*sqrt(r),r*2.6)),m=fbm(vec3(ca*r*1.3+5.,sa*r*1.3,r*7.));
 float edge=smoothstep(2.55,3.2,r)*(1.-smoothstep(6.5,11.,r)),dens=edge*smoothstep(.22,.78,n*.72+m*.42);
 float dop=pow(clamp(1.+.19*dot(normalize(vec3(-p.z,0,p.x)),-dir),.5,1.5),2.2),heat=pow(3./r,1.25);
 vec3 col=mix(hot*vec3(.95,.35,.1),hot,smoothstep(.18,.55,heat));col=mix(col,vec3(1.,.93,.78),smoothstep(.55,1.05,heat));
 return vec4(col*dens*dop*(.75+2.9*heat*heat),clamp(dens*1.15,0.,.96));}
void main(){vec2 q=(uv-c)*vec2(asp,1.)*zoom;float cr=cos(roll),sr=sin(roll);q=mat2(cr,-sr,sr,cr)*q;
 vec3 pos=15.*vec3(sin(az)*cos(inc),sin(inc),-cos(az)*cos(inc)),f=normalize(-pos),rt=normalize(cross(vec3(0,1,0),f)),up=cross(f,rt);
 vec3 v=normalize(f+q.x*rt+q.y*up),p=pos,L=cross(p,v),col=vec3(0),hv=normalize(vec3(pos.x,0,pos.z));float h2=dot(L,L),al=0.;vec4 nr=vec4(0);bool hole=false;int hits=0;
 for(int i=0;i<230;i++){float r2=dot(p,p),r=sqrt(r2),dt=clamp(r*.055,.02,.6);if(r<1.02){hole=true;break;}if(r>19.&&dot(p,v)>0.)break;
  vec3 o=p;v+=-1.5*h2*p/(r2*r2*r)*dt;p+=v*dt;
  if(o.y*p.y<0.){vec3 x=mix(o,p,o.y/(o.y-p.y));float rr=length(x);if(rr>2.5&&rr<11.){vec4 d=disk(x,normalize(v));col+=(1.-al)*d.rgb;if(hits==0&&dot(x,hv)>0.)nr=d;al+=(1.-al)*d.a;}hits++;}
  if(al>.985)break;}
 if(!hole)col+=(1.-al)*stars(normalize(v));A=vec4(col,1.);B=nr;}'''
_W_TUNNEL = _W_HEAD + '''
void main(){vec2 q=(uv-c)*vec2(asp,1.)*zoom;float r=length(q)+1e-3,a=atan(q.y,q.x)+.5*roll,z=.55/r;vec3 col=vec3(0);
 for(int k=0;k<3;k++){float n=70.+50.*float(k),g=(a/6.28318+.5)*n,h=h31(vec3(floor(g),float(k),3.)),s=fract(h*7.+z*(.35+.3*h)+t*(1.1+1.6*h));
  float l=pow(s,14.)*smoothstep(.0,.5,r)*smoothstep(.5,.1,abs(fract(g)-.5));col+=(h<.45?vec3(.48,.36,1.):(h<.75?vec3(1.,.42,.16):vec3(.2,.8,1.)))*l*1.5;}
 float n=fbm(vec3(q*2.2,t*.5));col+=vec3(.20,.06,.55)*n*n*1.1/(.6+r)+vec3(1.,.72,.9)*exp(-r*7.)*.9;A=vec4(col,1.);B=vec4(0);}'''


class _Worlds:
    """One small off-screen renderer, shared by every effect. ok is False when the computer can't do it."""
    def __init__(s):
        s.ok, s.size, s.p = False, None, {}
        try:
            import moderngl
            s.gl = moderngl; s.x = moderngl.create_standalone_context(); b = s.x.buffer(np.float32([-1, -1, 3, -1, -1, 3]).tobytes())
            for n, src in (('hole', _W_HOLE), ('tunnel', _W_TUNNEL)):
                g = s.x.program(vertex_shader=_W_VS, fragment_shader=src); s.p[n] = (g, s.x.vertex_array(g, [(b, '2f', 'p')]))
            s.ok = True
        except Exception as ex: print(f'  (no graphics card access, using the spotlight look instead: {str(ex)[:120]})', flush=True)

    def draw(s, name, W, H, unit, cx, cy, layer=0, **u):
        """unit: how many output pixels one scene unit takes. cx, cy: where the centre of the scene lands. layer 1: only the part in front."""
        k = min(1.0, 1500 / max(W, H)) * (1.0 if W * H > 700000 else 1.5); w, h = int(W * k), int(H * k)
        if s.size != (w, h):
            s.tex = [s.x.texture((w, h), 4, dtype='f2') for _ in 'ab']; s.f = s.x.framebuffer(s.tex); s.size = (w, h)
        g, v = s.p[name]; s.f.use(); u.update(asp=W / H, zoom=H / 2 / unit, c=(2 * cx / W - 1, 1 - 2 * cy / H))
        for a, b in u.items():
            if a in g: g[a].value = b
        v.render(s.gl.TRIANGLES, 3); s.x.finish()
        a = np.frombuffer(s.f.read(components=4, attachment=layer, dtype='f2'), np.float16).reshape(h, w, 4)[::-1].astype(np.float32)
        return cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA if k >= 1 else cv2.INTER_CUBIC)


_wgl = None
def worlds():
    global _wgl
    if _wgl is None: _wgl = _Worlds()
    return _wgl


def _w_light(fn):
    """The scenery is soft, so it's drawn at about half size. The speaker's full-size detail then goes back on top, so they stay sharp.
    Each effect says where the speaker ended up (c.move) and where their detail belongs (c.keep)."""
    def run(c, e):
        if e.name != 'glass-break' and not worlds().ok: return fn(c, e)
        full, W, H, face = c.img, c.W, c.H, (c.fx, c.fy, c.fw); k = max(540 / min(W, H), .5); mask = c.m
        if k > .85: return fn(c, e)
        w, h = int(round(W * k / 2)) * 2, int(round(H * k / 2)) * 2; small = cv2.resize(full, (w, h), interpolation=cv2.INTER_AREA)
        c.img, c.m, c.W, c.H = small.copy(), cv2.resize(mask, (w, h), interpolation=cv2.INTER_AREA), w, h; c.fx, c.fy, c.fw = (v * w / W for v in face)
        c.move, c.keep, c.same = np.float32([[1, 0, 0], [0, 1, 0]]), None, False; fn(c, e); out = c.img; keep = c.keep
        c.W, c.H = W, H; c.fx, c.fy, c.fw = face; c.m = mask
        if c.same: c.img = full; return
        out = cv2.resize(out, (W, H), interpolation=cv2.INTER_CUBIC)
        if keep is not None:
            d = full - cv2.resize(small, (W, H), interpolation=cv2.INTER_CUBIC); M = c.move.copy(); M[:, 2] *= W / w
            if not np.allclose(M, [[1, 0, 0], [0, 1, 0]], atol=1e-4): d = cv2.warpAffine(d, M, (W, H), flags=cv2.INTER_LINEAR)
            out += d * cv2.resize(np.float32(keep), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        c.img = np.clip(out, 0, 1)
    return run


def _w_then(M, N):
    """First move M, then move N."""
    return np.float32((np.vstack([N, [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]]))[:2])


def _w_blur(x, s):
    """A wide blur, done small, so it stays quick at full size."""
    k = max(1, int(s / 4))
    if k == 1: return cv2.GaussianBlur(x, (0, 0), s)
    h, w = x.shape[:2]; y = cv2.GaussianBlur(cv2.resize(x, (max(2, w // k), max(2, h // k)), interpolation=cv2.INTER_AREA), (0, 0), s / k)
    return cv2.resize(y, (w, h), interpolation=cv2.INTER_LINEAR)


_w_tone = lambda x: 1 - np.exp(-1.25 * np.maximum(x, 0))
def _w_bloom(c, x, k=.5):
    b = np.maximum(x - .45, 0); u = c.W / 456; return x + k * (_w_blur(b, 5 * u) + .8 * _w_blur(b, 16 * u) + .7 * _w_blur(b, 42 * u))


def _w_solid(c):
    """Fill small holes in the cut-out: background is whatever joins up with the space beside and above the shoulders."""
    n, lab, st, _ = cv2.connectedComponentsWithStats((c.m < .9).astype(np.uint8), connectivity=4); y = int(clamp(c.fy + .9 * c.fw, 1, c.H)); up = set(np.unique(lab[:y])) | {0}
    bad = [k for k in range(1, n) if k not in up and st[k, cv2.CC_STAT_AREA] < 1.1 * c.fw * c.fw]; hole = np.isin(lab, bad)
    b = c.m[y:] > .9; gap = np.maximum.accumulate(b, 0) & np.maximum.accumulate(b[::-1], 0)[::-1] & ~b       # small gaps at the picture's edge: body above and body below
    n, lab, st, _ = cv2.connectedComponentsWithStats(gap.astype(np.uint8), connectivity=4); few = [k for k in range(1, n) if 9 < st[k, cv2.CC_STAT_AREA] < .15 * c.fw * c.fw and st[k, cv2.CC_STAT_HEIGHT] < .6 * c.fw]
    if few: hole[y:] |= np.isin(lab, few)
    if hole.any(): c.m = np.maximum(c.m, np.clip(_w_blur(cv2.dilate(hole.astype(np.float32), np.ones((9, 9), np.uint8)), max(1., c.fw / 120)) * 2, 0, 1))


def _w_empty_room(c, e):
    """An empty copy of the room (made once): the space behind the speaker is filled in from the wall around."""
    if 'w_room' not in e.state:
        f = c.fw / 205; big = cv2.dilate(c.m, np.ones((int(25 * f) | 1,) * 2, np.uint8)); w0 = (big < .05).astype(np.float32); acc = c.img * w0[..., None]; cur = w0.copy()
        for s in (10, 24, 60, 130, 260, 520):
            b, w = _w_blur(c.img * w0[..., None], s * f), _w_blur(w0, s * f); ok = (cur < .5) & (w > .04); acc[ok] = (b / np.maximum(w, 1e-4)[..., None])[ok]; cur[ok] = 1
        if (cur < .5).any(): acc[cur < .5] = acc[cur > .5].mean(0) if (cur > .5).any() else .1
        h = _w_blur(1 - w0, 5 * f)[..., None]; R = np.clip(acc * (1 - h) + _w_blur(acc, 6 * f) * h, 0, 1); R[:3], R[-3:], R[:, :3], R[:, -3:] = R[3], R[-4], R[:, 3:4], R[:, -4:-3]; e.state['w_room'] = R      # no dark line from the picture's edge
    return e.state['w_room']


def _w_person(c, left, right, amt, dark=.95):
    """The speaker cut out, colours untouched inside, with coloured light along the outline only."""
    a = c.m; s = c.fw / 205; core = (cv2.erode(a, np.ones((int(9 * s) | 1,) * 2, np.uint8)) > .86).astype(np.float32); k = _w_blur(core, 4 * s) + 1e-4
    fill = _w_blur(c.img * core[..., None], 4 * s) / k[..., None]; far = np.clip(1 - 40 * k, 0, 1)[..., None]; fill = fill * (1 - far) + c.img * far; w = np.clip(cv2.GaussianBlur(core, (0, 0), 1.6 * s) * 1.15, 0, 1)[..., None]   # no room colour left on the edge
    c.core = w[..., 0]; col = c.img * w + fill * (1 - w); i1, i2 = (np.clip(1 - _w_blur(a, r * s), 0, 1) * a for r in (9, 3.2))
    xx, yy = grid(c); side = np.clip((xx - c.fx) / (1.46 * c.fw) + .5, 0, 1)[..., None]; up = np.clip(1.25 - (yy - c.fy + .84 * c.fw) / (3.7 * c.fw), .35, 1)[..., None]
    return col * dark + (left * (1 - side) + right * side) * (i1 + 1.5 * i2)[..., None] * amt * up


def _w_face_free(c, k=.97):
    xx, yy = grid(c); return (1 - k * np.exp(-(((xx - c.fx) / (.52 * c.fw)) ** 4 + ((yy - c.fy) / (.80 * c.fw)) ** 4)))[..., None]


_W_EMBERS = np.random.default_rng(5).random((520, 6)).astype(np.float32)
def _w_embers(c, t, front, cols):
    """Small glowing sparks circling the speaker, some in front, some behind."""
    Q = _W_EMBERS; f = c.fw / 205; wide = max(1., c.W / (456 * f)); out = np.zeros((c.H, c.W, 3), np.float32)
    a = Q[:, 0] * 6.2832 + np.round(1 + Q[:, 2]) * t * .97; z = np.sin(a); rad = (175 + 300 * Q[:, 1] ** 1.3) * f * wide ** .6; x = rad * np.cos(a); y = c.fy + (190 - (Q[:, 3] - .42) * 560 * max(1, c.H / (640 * f)) ** .7) * f + z * rad * .17 - x * .16
    dp = 1 / (1 - .42 * z); x = c.fx + x * dp ** .6; sel = np.nonzero((z > .12) if front else (z <= .12))[0][::2 if front else 1]; lay = np.zeros((len(cols), c.H, c.W), np.uint8)
    for i in sel:
        vx = -np.sin(a[i]) * (2 + 5 * Q[i, 4] ** 2) * dp[i] * f; b = .35 + .65 * np.sin(t * 9 + Q[i, 2] * 40) ** 2; th = max(1, int(round((1 if Q[i, 4] < .8 else 2 if Q[i, 4] < .95 else 3) * f)))
        cv2.line(lay[i % len(cols)], (int((x[i] - vx) * 16), int((y[i] + vx * .16) * 16)), (int((x[i] + vx) * 16), int((y[i] - vx * .16) * 16)), int(255 * b), th, cv2.LINE_AA, 4)
    for l, col in zip(lay, cols): out += l[..., None].astype(np.float32) / 255 * col
    return out + 1.2 * _w_blur(out, 2.2 * f) + 1.6 * _w_blur(out, 8 * f)


def _w_zoomblur(c, im, s, n=8):
    if s < .004: return im
    o = np.zeros_like(im)
    for j in range(n):
        z = 1 + s * j / (n - 1); o += cv2.warpAffine(im, np.float32([[z, 0, c.fx * (1 - z)], [0, z, c.fy * (1 - z)]]), (c.W, c.H), borderMode=cv2.BORDER_REPLICATE)
    return o / n


def _w_split(im, k):
    if k < .5: return im
    h, w = im.shape[:2]; o = im.copy()
    for ch, d in ((0, k), (2, -k)): o[..., ch] = cv2.warpAffine(im[..., ch], np.float32([[1, 0, d], [0, 1, 0]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
    return o


def _w_shift(c, S):
    if getattr(c, 'keep', None) is not None: c.move = _w_then(c.move, S); c.keep = cv2.warpAffine(np.float32(c.keep), S, (c.W, c.H))


def _w_hit(c, t, col, flash=.7):
    """A flash, a shockwave ring and a short shake, right on a scene change."""
    if t < 0 or t > .6: return
    f = c.fw / 205; xx, yy = grid(c); a = t / .6; r = (60 + 640 * (1 - (1 - a) ** 2.2)) * f; d = np.hypot(xx - c.fx, yy - c.fy - 150 * f)
    ring = (np.exp(-((d - r) / ((4 + 16 * a) * f)) ** 2) + .35 * np.exp(-((d - r) / ((20 + 50 * a) * f)) ** 2)) * (1 - a) ** 1.4 * .8
    c.img = _w_add(c.img, ring[..., None] * col); fl = flash * math.exp(-t * 17)
    if fl > .02: c.img = _w_add(c.img, np.float32(fl))
    if t < .3: k = (1 - t / .3) ** 2 * 12 * f; S = np.float32([[1, 0, k * math.sin(t * 95)], [0, 1, k * math.cos(t * 83)]]); c.img = cv2.warpAffine(c.img, S, (c.W, c.H), borderMode=cv2.BORDER_REPLICATE); _w_shift(c, S)


def _w_hole(c, t, hot):
    """The scene behind the speaker, and the half of the ring that passes in front of the chest."""
    g, u = worlds(), dict(t=t + 20, roll=-.20 + .05 * math.sin(t * .8), az=.12 * math.sin(t * .6), hot=tuple(float(v) for v in hot))
    w = g.draw('hole', c.W, c.H, 3.02 * c.fw * (1 + .06 * math.sin(t * .9)), c.fx, c.fy + .25 * c.fw, inc=.21 + .03 * math.sin(t * .7), **u)
    n = g.draw('hole', c.W, c.H, 2.29 * c.fw, c.fx, c.fy + .80 * c.fw, layer=1, inc=.135 + .025 * math.sin(t * .7), **u)
    return np.clip(_w_bloom(c, _w_tone(w[..., :3])), 0, 1.6), _w_tone(n[..., :3]) * 1.05, n[..., 3:]


def _w_ring_front(c, near, na):
    """Lay the front of the ring over the chest, never over the face."""
    _, yy = grid(c); k = _w_sm(c.fy + .67 * c.fw, c.fy + .94 * c.fw, yy)[..., None] * c.m[..., None]
    c.img = c.img * (1 - na * k * .8) + near * k; c.img = _w_add(c.img, _w_blur(near * k, 12 * c.fw / 205) * .75)


def _w_fallback(c, e):
    e.o.setdefault('text', ''); e.o['look'] = 'sparkle'; return EFFECTS['spotlight'][0](c, e)


@effect('black-hole', 'the room falls into a burning black hole behind you, its ring passing in front of your chest')
@_w_light
def fx_black_hole(c, e):
    if not worlds().ok: return _w_fallback(c, e)
    hot = np.float32(rgb(e.o.get('color'), (255, 133, 36))) / 255; k_in = _w_sm(0, .22, c.lt) if e.o.get('enter', 'suck') != 'none' else 1.; k_out = _w_sm(0, .16, e.d - c.lt) if e.o.get('exit', 'flash') != 'none' else 1.
    _w_solid(c); empty = _w_empty_room(c, e); face_cam(c, 1 + (float(e.o.get('push', 1.06)) - 1) * ease_inout(c.lt / e.d), .42)
    room = c.img.copy(); wl, near, na = _w_hole(c, c.t, hot); warm = [hot, hot, np.float32([1., .85, .6])]
    wl = _w_add(wl, _w_embers(c, c.t, False, warm) * .8); p = _w_person(c, hot, hot * np.float32([1., 1.1, 1.2]), .95, .93)
    if k_in < 1:      # the room is pulled into the centre first
        z = 1 + 2.2 * k_in ** 2; xx, yy = grid(c); r = np.hypot(xx - c.fx, yy - c.fy) / c.fw; tw = 1.6 * k_in * np.exp(-r * .9); dx, dy = xx - c.fx, yy - c.fy
        s = cv2.remap(empty, np.float32(c.fx + (dx * np.cos(tw) - dy * np.sin(tw)) * z), np.float32(c.fy + (dx * np.sin(tw) + dy * np.cos(tw)) * z), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        wl = np.clip(s, 0, 1) * (1 - k_in) + wl * k_in; p = room * (1 - k_in) + p * k_in
    m = c.m[..., None]; c.img = np.clip(wl, 0, 1) * (1 - m) + np.clip(p, 0, 1) * m
    _w_ring_front(c, near * k_in, na * k_in); c.img = _w_add(c.img, _w_embers(c, c.t, True, warm) * _w_face_free(c) * k_in)
    _, yy = grid(c); c.keep = c.core * (1 - np.clip(na[..., 0] + near.max(2), 0, 1) * k_in * _w_sm(c.fy + .67 * c.fw, c.fy + .94 * c.fw, yy))
    if e.o.get('enter', 'suck') != 'none': _w_hit(c, c.lt - .2, hot, .45)
    if k_out < 1: c.keep = None; c.img = _w_add(_w_zoomblur(c, c.img, .2 * (1 - k_out)), np.float32(.75 * (1 - k_out)))
    c.img = np.clip(c.img, 0, 1)


def _w_mini(c, e, cut, col):
    """One copy: a small glowing frame with the speaker stepping out of the top."""
    w, h, pad = e.state['w_mini']; u = w / 228; key = 'w_card' + str(col)
    if key not in e.state:           # the frame itself never changes, so it's drawn once per colour
        ys, xs = np.mgrid[0:h + 2 * pad, 0:w + 2 * pad].astype(np.float32); R = w * .06
        dx = np.abs(xs - (w / 2 + pad - .5)) - (w / 2 - R); dy = np.abs(ys - (h / 2 + pad - .5)) - (h / 2 - R); d = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - R
        m = np.clip(.5 - d, 0, 1); line = np.clip(2.6 * u - np.abs(d + u), 0, 1); g = np.clip(1 - np.hypot(xs - pad - w / 2, ys - pad - h * .42) / (h * .62), 0, 1)
        e.state[key] = tuple(np.float32(v) for v in (np.dstack([col * (.18 + .85 * g[..., None] ** 1.5) * m[..., None], m]), np.maximum(m, (xs > pad) & (xs < pad + w) & (ys < pad + R))[..., None], line, ys > pad + h * .5, np.clip(col * .6 + .45, 0, 1), _w_blur(line, 9 * u)[..., None] * col * 1.6))
    o, room, line, low, bright, glow = e.state[key]; p = cut.astype(np.float32) / 255 * room; p[..., :3] += col * (np.clip(1 - _w_blur(p[..., 3], 4 * u), 0, 1) * p[..., 3])[..., None] * 1.3
    o = o * (1 - p[..., 3:]) + p; nl = (line * np.maximum(p[..., 3] < .4, low))[..., None]; o[..., :3] = o[..., :3] * (1 - nl) + bright * nl; o[..., 3:] = np.maximum(o[..., 3:], nl)
    o[..., :3] += glow; return o


@effect('clone-tunnel', 'the camera pulls back into a neon tunnel full of moving copies of you, each a beat behind the last')
@_w_light
def fx_clone_tunnel(c, e):
    if not worlds().ok: return _w_fallback(c, e)
    back = float(e.o.get('back', .82)); n = int(e.o.get('count', 23)); u = c.lt; cols = [W_ORANGE, W_VIOLET, W_CYAN, W_PINK]; H, W = c.H, c.W
    if 'w_mini' not in e.state: w = int(1.15 * c.fw); e.state['w_mini'] = (w, int(w * 1.24), int(w * .22)); e.state['w_hist'] = []
    _w_solid(c); p = _w_person(c, W_CYAN, W_PINK, .95, .97); cut = np.dstack([np.clip(p, 0, 1) * c.m[..., None], c.m])
    mw, mh, pad = e.state['w_mini']; ms = mw * .52 / (.9 * c.fw); A = np.float32([[ms, 0, mw / 2 + pad - c.fx * ms], [0, ms, pad * .55 - (c.fy - .84 * c.fw) * ms]])
    e.state['w_hist'].append((cv2.warpAffine(cv2.GaussianBlur(cut, (0, 0), .5), A, (mw + 2 * pad, mh + 2 * pad), flags=cv2.INTER_AREA) * 255).astype(np.uint8)); hist = e.state['w_hist']
    z_ = 1 + (back - 1) * _w_sm(0, .25, u) * _w_sm(0, .2, e.d - u); f = c.fw / 205; ox, oy = clamp(c.fx * (1 - z_), 0, W * (1 - z_)), H * (1 - z_) * .72; A = np.float32([[z_, 0, ox], [0, z_, oy]])      # the camera pulls back
    cut = cv2.warpAffine(cut, A, (W, H), flags=cv2.INTER_AREA); fx, fy = c.fx * z_ + ox, c.fy * z_ + oy; edge = None
    if z_ < .995:                    # the whole shot sits in a glowing frame, and the copies fly past behind it
        xx, yy = grid(c); R = .16 * c.fw; hw, hh = W * z_ / 2, H * z_ / 2; dx, dy = np.abs(xx - ox - hw) - hw + R, np.abs(yy - oy - hh) - hh + R; d = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - R
        cut = cut * np.clip(.5 - d, 0, 1)[..., None]; k = _w_sm(.995, .93, z_); line = np.clip(2.6 * f - np.abs(d + f), 0, 1) * k; side = np.clip((xx - ox) / (2 * hw), 0, 1)[..., None]; edge = (line + _w_blur(line, 7 * f) * 1.6)[..., None] * (W_CYAN * (1 - side) + W_PINK * side) * 1.1
    tn = worlds().draw('tunnel', W, H, 1.6 * c.fw, fx, fy, t=u * 1.2 + 4, roll=u * 1.6); full = np.clip(_w_bloom(c, _w_tone(tn[..., :3]), .45), 0, 1.4)
    ph = u * 3 + 2.2; wide = max(1., min(W, H) / (456 * f)) ** .7
    for z, k in sorted((((k - ph) % n) / n, k) for k in range(n))[::-1]:
        s = .25 / (z + .10) ** 1.05; th = k * 2.39996 + u * .6; rad = (205 + 20 * math.sin(k * 1.7)) * s ** .75 * f * wide; fade = float(_w_sm(1., .88, z) * _w_sm(.0, .07, z))
        if fade < .01: continue
        im = _w_mini(c, e, hist[max(0, len(hist) - 1 - int(k * c.fps / 6) % max(1, len(hist)))], cols[k % 4])
        if s > 1.45: im = _w_blur(im, min(6, (s - 1.25) * 3.2) * f)
        s1 = s * .60 * 228 * f / mw * wide; M = cv2.getRotationMatrix2D((im.shape[1] / 2, im.shape[0] / 2), 9 * math.sin(k * 2.1 + u * 1.5), s1); M[:, 2] += [fx + rad * math.cos(th) - im.shape[1] / 2, fy + rad * math.sin(th) * 1.1 - im.shape[0] / 2]
        q = np.float32([[0, 0, 1], [im.shape[1], 0, 1], [0, im.shape[0], 1], [im.shape[1], im.shape[0], 1]]) @ M.T; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 1, (W, H))
        if x1 - x0 < 2 or y1 - y0 < 2: continue
        M[:, 2] -= [x0, y0]; l = cv2.warpAffine(im, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_AREA if s1 < .7 else cv2.INTER_LINEAR); blk = full[y0:y1, x0:x1]      # only touch the pixels this copy covers
        blk *= 1 - np.clip(l[..., 3:], 0, 1) * fade; blk += l[..., :3] * (fade * (.42 + .62 * min(1, s * .9)))
    full = _w_add(full, _w_embers(c, c.t, False, cols) * .8); pun = max(0, 1 - u / .36) ** 3; full = _w_split(_w_zoomblur(c, full, .22 * pun), 9 * pun * f)
    c.img = full * (1 - cut[..., 3:]) + cut[..., :3]; c.move = A; c.keep = cv2.warpAffine(c.core, A, (W, H)) * (cut[..., 3] > .98)
    if edge is not None: c.img = _w_add(c.img, edge * (1 - .97 * np.exp(-(((grid(c)[0] - fx) / (.56 * c.fw)) ** 4 + ((grid(c)[1] - fy) / (.9 * c.fw)) ** 4)))[..., None])
    c.img = _w_add(c.img, _w_embers(c, c.t, True, cols) * _w_face_free(c)); _w_hit(c, u, W_PINK, .75)
    out = 1 - _w_sm(0, .16, e.d - u)
    if out > 0: c.keep = None; c.img = _w_add(_w_zoomblur(c, c.img, .2 * out), np.float32(.75 * out))
    c.img = np.clip(c.img, 0, 1)


def _w_shards(c):
    rng = np.random.default_rng(11); W, H = c.W, c.H; f = c.fw / 205; ctr = np.float32([c.fx, c.fy + .5 * c.fw]); R = math.hypot(max(c.fx, W - c.fx), max(c.fy, H - c.fy)); n = int(150 * min(2.0, max(1., W * H / (456 * 564 * f * f)) ** .5))
    r = np.concatenate([rng.random(n // 2) ** .8 * 190 * f, rng.random(n - n // 2) ** .6 * R]); a = rng.random(n) * 6.2832; pts = np.stack([ctr[0] + r * np.cos(a), ctr[1] + r * np.sin(a)], 1); pts = pts[(pts[:, 0] > 2) & (pts[:, 0] < W - 3) & (pts[:, 1] > 2) & (pts[:, 1] < H - 3)]
    s = cv2.Subdiv2D((-4 * W, -4 * H, 10 * W, 10 * H)); [s.insert((float(x), float(y))) for x, y in pts]; box = np.float32([[0, 0], [W, 0], [W, H], [0, H]]); out = []
    for q in s.getVoronoiFacetList([])[0]:
        ar, p = cv2.intersectConvexConvex(np.float32(q), box)
        if p is None or ar < 40 * f * f: continue
        p = p[:, 0]; g = p.mean(0); d = g - ctr; L = float(np.hypot(*d)) + 1e-3; k = rng.random(6); ax = np.array([k[2] - .5, k[3] - .5, .35 * (k[4] - .5)])
        out.append(dict(p=p, g=g, L=L / f, u=d / L, v=((150 + 420 * k[0]) * math.exp(-L / f / 420) + 60) * f, z=(-130 - 640 * k[1] ** 1.4) * f, ax=ax / np.linalg.norm(ax), sp=1.5 + 4.2 * k[5], area=ar / f / f))
    return out


def _w_glass(c, sh, room, age, front):
    """The room's pieces in the air. front: None = all of them, else only those that have (or haven't) passed the speaker."""
    W, H = c.W, c.H; f = c.fw / 205; F0 = 900 * f; out = np.zeros((H, W, 4), np.float32); ex = 1 - math.exp(-age * 4.2); todo = []
    for o in sh:
        z = o['z'] * (ex * .85 + age * .34); dist = o['v'] * (ex * .62 + age * .36); gx, gy = o['g'] + o['u'] * dist
        isf = o['L'] > 205 and not (abs(gx - c.fx) < .73 * c.fw and gy < c.fy + .72 * c.fw)      # never in front of the face
        if front is None or isf == front: todo.append((z, o, dist))
    for z, o, dist in sorted(todo, key=lambda x: -x[0]):
        th = o['sp'] * (ex * .28 + age * .42); a = o['ax']; K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); Rm = np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K
        g = np.array([o['g'][0] - c.fx + o['u'][0] * dist, o['g'][1] - c.fy + o['u'][1] * dist + 70 * f * age * age, z]); proj = lambda P: (np.c_[c.fx + P[:, 0] * F0 / (F0 + P[:, 2]), c.fy + P[:, 1] * F0 / (F0 + P[:, 2])]).astype(np.float32)
        P = np.c_[o['p'] - o['g'], np.zeros(len(o['p']))] @ Rm.T + g
        if (F0 + P[:, 2]).min() < 120 * f: continue
        q = proj(P); x0, y0 = np.maximum(np.floor(q.min(0) - 3).astype(int), 0); x1, y1 = np.ceil(q.max(0) + 3).astype(int); x1, y1 = min(x1, W), min(y1, H)
        if x1 - x0 < 3 or y1 - y0 < 3: continue
        b = np.float32([[-60, -60, 0], [60, -60, 0], [60, 60, 0], [-60, 60, 0]]); Hm = cv2.getPerspectiveTransform(np.float32(b[:, :2] + o['g']), proj(b @ Rm.T + g) - np.float32([x0, y0]))
        im = cv2.warpPerspective(room, Hm, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m = np.zeros((y1 - y0, x1 - x0), np.uint8); ed = m.copy(); qi = ((q - [x0, y0]) * 16).astype(np.int32)
        cv2.fillConvexPoly(m, qi, 255, cv2.LINE_AA, 4); cv2.polylines(ed, [qi], True, 255, max(1, int(round((2 if o['area'] > 900 else 1) * f))), cv2.LINE_AA, 4); m, ed = m.astype(np.float32) / 255, ed.astype(np.float32) / 255 * .8
        n = Rm[:, 2] * np.sign(Rm[2, 2] + 1e-6); sp = max(0., float(n @ np.array([.42, -.38, .82]))) ** 26
        im = im * (.42 + .62 * abs(n[2])) + sp * .75 + ed[..., None] * (.35 + .5 * sp); al = np.clip(m * .93 + ed * .3, 0, 1) * min(1, max(0, (F0 + z - 140 * f) / (160 * f)))
        blk = out[y0:y1, x0:x1]; blk[...] = blk * (1 - al[..., None]) + np.dstack([im * al[..., None], al])
    return out


@effect('glass-break', 'the room behind you cracks, then bursts like glass past the camera, with the black hole behind it')
@_w_light
def fx_glass_break(c, e):
    hot = np.float32(rgb(e.o.get('color'), (255, 133, 36))) / 255; bu = float(e.o['burst']) - e.start if e.o.get('burst') else min(.9, e.d * .3); cr = max(0., bu - .5); u = c.lt; f = c.fw / 205; _w_solid(c); m = c.m[..., None]
    if 'w_sh' not in e.state: e.state['w_sh'] = _w_shards(c)
    room, sh = _w_empty_room(c, e), e.state['w_sh']
    if u < cr: c.same = True; return
    if worlds().ok: wl, near, na = _w_hole(c, c.t, hot)
    else: xx, yy = grid(c); wl = np.exp(-np.hypot(xx - c.fx, yy - c.fy) / (2.2 * c.fw))[..., None] * hot; near = na = None
    if u < bu:                       # cracks race out from behind the speaker, fire showing through the gaps
        k = (u - cr) / max(1e-3, bu - cr); xx, yy = grid(c); d = np.hypot(xx - c.fx, yy - c.fy - .5 * c.fw); R = math.hypot(c.W, c.H); rad = 40 * f + R * k ** .8; seen = _w_sm(rad + 30 * f, rad - 60 * f, d)[..., None]
        L = np.zeros((c.H, c.W), np.uint8); [cv2.polylines(L, [(o['p'] * 16).astype(np.int32)], True, 255, max(1, int(round(f))), cv2.LINE_AA, 4) for o in sh]; L = (L.astype(np.float32) / 255 * _w_sm(rad, rad - 90 * f, d))[..., None]
        g = _w_glass(c, sh, room, .004 + .030 * k ** 1.5, None); bg = c.img * (1 - seen) + (np.clip(wl * 1.35, 0, 1) * (1 - g[..., 3:]) + g[..., :3]) * seen; bg = bg + L * (1 - .45 * k) * .85 + _w_blur(L, 4 * f).reshape(c.H, c.W, 1) * hot * 1.1
        p = _w_person(c, hot, hot, .55 * k, 1.); j = 2.2 * k * f; bg = cv2.warpAffine(np.clip(bg, 0, 1), np.float32([[1, 0, j * math.sin(u * 72)], [0, 1, j * math.cos(u * 57)]]), (c.W, c.H), borderMode=cv2.BORDER_REPLICATE); c.img = np.clip(bg * (1 - m) + p * m, 0, 1); c.keep = np.maximum(c.core, (1 - seen[..., 0]) * (1 - c.m)); return
    age = u - bu; warm = [hot, hot, np.float32([1., .85, .6])]; wl = _w_add(wl, _w_embers(c, c.t, False, warm) * .8); g = _w_glass(c, sh, room, age, False); wl = wl * (1 - g[..., 3:]) + g[..., :3]
    c.img = np.clip(wl, 0, 1) * (1 - m) + np.clip(_w_person(c, hot, hot * np.float32([1., 1.1, 1.2]), .95, .93), 0, 1) * m
    if near is not None: _w_ring_front(c, near, na)
    c.keep = c.core if near is None else c.core * (1 - np.clip(na[..., 0] + near.max(2), 0, 1) * _w_sm(c.fy + .67 * c.fw, c.fy + .94 * c.fw, grid(c)[1]))
    c.img = _w_add(c.img, _w_embers(c, c.t, True, warm) * _w_face_free(c)); g = _w_glass(c, sh, room, age, True); c.img = c.img * (1 - g[..., 3:]) + g[..., :3]; c.keep = c.keep * np.clip(1 - 1.2 * g[..., 3], 0, 1); _w_hit(c, age, hot, .62)
    out = 1 - _w_sm(0, .16, e.d - u) if e.o.get('exit', 'flash') != 'none' else 0
    if out > 0: c.keep = None; c.img = _w_add(_w_zoomblur(c, c.img, .2 * out), np.float32(.75 * out))
    c.img = np.clip(c.img, 0, 1)
