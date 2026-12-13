# project world points into a 9:16 camera: prints x,y in [-1,1] (x right, y up) and depth
import sys, json, math
def proj(C, T, fov, pts):
    f = [T[i]-C[i] for i in range(3)]; n = math.sqrt(sum(v*v for v in f)); f = [v/n for v in f]
    up = [0,1,0]; r = [f[1]*up[2]-f[2]*up[1], f[2]*up[0]-f[0]*up[2], f[0]*up[1]-f[1]*up[0]]; rn = math.sqrt(sum(v*v for v in r)); r = [v/rn for v in r]
    u = [r[1]*f[2]-r[2]*f[1], r[2]*f[0]-r[0]*f[2], r[0]*f[1]-r[1]*f[0]]
    th = math.tan(math.radians(fov/2)); tw = th*9/16; out = {}
    for k, P in pts.items():
        d = [P[i]-C[i] for i in range(3)]; z = sum(d[i]*f[i] for i in range(3)); x = sum(d[i]*r[i] for i in range(3)); y = sum(d[i]*u[i] for i in range(3))
        out[k] = (round(x/(z*tw), 2), round(y/(z*th), 2), round(z, 2))
    return out
if __name__ == '__main__':
    a = json.loads(sys.argv[1]); print(proj(a['C'], a['T'], a.get('fov', 40), a['P']))
