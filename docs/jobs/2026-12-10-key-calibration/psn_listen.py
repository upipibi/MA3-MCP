import socket,struct,re,sys,time,subprocess,os,json
cfg=open(os.path.expanduser("~/Developer/openfollow/config.toml")).read()
grp=re.search(r'^psn_mcast_ip\s*=\s*"([^"]+)"',cfg,re.M).group(1)
m=re.search(r'^psn_(?:mcast_)?port\s*=\s*(\d+)',cfg,re.M); port=int(m.group(1)) if m else 56565
iface=re.search(r'^psn_source_iface\s*=\s*"([^"]*)"',cfg,re.M).group(1) or "en0"
ip=subprocess.run(["ipconfig","getifaddr",iface],capture_output=True,text=True).stdout.strip()
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM,socket.IPPROTO_UDP)
s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
try: s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEPORT,1)
except Exception: pass
s.bind(("",port))
s.setsockopt(socket.IPPROTO_IP,socket.IP_ADD_MEMBERSHIP,socket.inet_aton(grp)+socket.inet_aton(ip))
s.settimeout(3)
def chunks(b):
    i=0
    while i+4<=len(b):
        h=struct.unpack_from("<I",b,i)[0]; cid=h&0xFFFF; ln=(h>>16)&0x7FFF; sub=h>>31
        yield cid,sub,b[i+4:i+4+ln]; i+=4+ln
want=float(sys.argv[1]) if len(sys.argv)>1 else 1.5
t0=time.time(); pos={}; n=0; names={}
while time.time()-t0<want:
    try: d,_=s.recvfrom(2000)
    except socket.timeout: break
    for cid,sub,body in chunks(d):
        if cid==0x6755:
            for c2,s2,b2 in chunks(body):
                if c2==1:
                    for tid,s3,b3 in chunks(b2):
                        for c4,s4,b4 in chunks(b3):
                            if c4==0 and len(b4)>=12:
                                pos.setdefault(tid,[]).append(struct.unpack("<3f",b4[:12])); n+=1
out={}
for tid,v in pos.items():
    k=len(v); avg=[sum(p[i] for p in v)/k for i in range(3)]
    spread=max(max(p[i] for p in v)-min(p[i] for p in v) for i in range(3))
    out[tid]={"n":k,"pos_m":[round(a,4) for a in avg],"spread_m":round(spread,4)}
print(json.dumps({"port":port,"iface":iface,"trackers":out}))
