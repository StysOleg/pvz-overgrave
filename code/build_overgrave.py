#!/usr/bin/env python3
"""PvZ: Overgrave builder (Sunless Team). Usage: build_overgrave.py <original exe> <LawnStrings.txt> <out dir>
Needs: pip install keystone-engine. Supports only PvZ 1.0.0.1051."""
import sys,struct,hashlib,os
from keystone import Ks,KS_ARCH_X86,KS_MODE_32
SHA='8e8eea73a85d7af311755708f5daf2786650cf3c032188b8315fcf99858c8342'
B=0x400000; ks=Ks(KS_ARCH_X86,KS_MODE_32)

# ---------- balance ----------
COST={1:50,41:200,9:25,0:100,7:225,5:200,18:275,40:350,22:200,26:100,29:150,
 3:75,23:150,30:175,4:25,2:175,20:150,17:75,14:100,15:150,21:75,
 8:0,10:100,42:200,12:75,31:75,32:125,34:125,39:350,44:300,47:600,43:275,
 38:75,28:200,36:0}
REFRESH={3:2500,20:6000,8:1000,36:3000,38:1500}
# seed unlocked by each award slot; slot 0 is the starting plant
ORDER=[0, 1,4,3,5,38,17,36,8,  9,11,2,10,7,13,20,16,  21,28,19,23,22,18,31,24,
       25,26,27,14,12,29,30,32,  33,34,37,6,35,15,39]
# type: (value, pick weight)
ZVAL={5:(5,1500),15:(3,1500),6:(4,2500),17:(4,1500),1:(3,1200),26:(4,2000)}
# level: zombies besides the basic one; levels divisible by 5 keep their special rules
LEVELS={1:[],2:[2],3:[2,15],4:[2,3,15],6:[2,3,4,15],7:[2,4,5],8:[3,4,5,15],9:[2,3,4,5,15],
 11:[2,5],12:[1,2],13:[1,4,5],14:[2,7],16:[2,8],17:[1,5,7],18:[1,4,8],19:[1,3,4,7,8],
 21:[2,6],22:[2,6,11],23:[1,4,11],24:[2,12,13],26:[2,6,14],27:[6,11,12,13],28:[1,5,7,14],29:[4,6,12,14,15],
 31:[2,17],32:[4,15,17],33:[2,16],34:[6,16,17],36:[2,5,18],37:[7,17,18],38:[1,4,8,16],39:[6,15,16,17,18],
 41:[2,26],42:[4,26],43:[2,20],44:[20,21,26],46:[2,22,26],47:[4,5,21,22],48:[2,23,26],49:[5,20,21,22,23,26]}
WAVES={1:8,2:10,3:10,4:14,6:20,7:20,8:30,9:30,11:20,12:20,13:20,14:20,16:20,17:20,18:20,19:30,
 21:20,22:20,23:20,24:30,26:20,27:30,28:30,29:30,31:20,32:20,33:20,34:30,36:20,37:30,38:30,39:30,
 41:20,42:20,43:20,44:30,46:30,47:30,48:30,49:30}
OLDPERM=set(range(40))

def build(src):
    assert hashlib.sha256(src).hexdigest()==SHA,'unsupported exe'
    assert sorted(ORDER)==list(range(40)),'award order must hold every seed once'
    d=bytearray(src); log=[]
    def w(va,new,old=None):
        o=va-B
        if old is not None: assert bytes(d[o:o+len(old)])==old,(hex(va),bytes(d[o:o+len(old)]).hex())
        d[o:o+len(new)]=new; log.append((va,len(new)))
    def i32(va,v): w(va,struct.pack('<i',v))
    def g32(va): return struct.unpack_from('<i',d,va-B)[0]
    # data tables
    for s,c in COST.items(): i32(0x69f2b0+36*s+16,c)
    for s,c in REFRESH.items(): i32(0x69f2b0+36*s+20,c)
    for t,(v,wt) in ZVAL.items(): i32(0x69da80+28*t+8,v); i32(0x69da80+28*t+20,wt); i32(0x69da80+28*t+16,1)
    T=0x6a35b0; first={}
    for t in range(33):
        for L in range(1,51):
            a=T+204*t+4*L
            if L in LEVELS: i32(a,1 if t==0 or t in LEVELS[L] or (t==9 and 8 in LEVELS[L]) or (t==24 and 23 in LEVELS[L]) else 0)
            elif t==1 and L<15: i32(a,0)
            if g32(a): first.setdefault(t,L)
    for t,L in first.items():
        if t not in (1,24,25): i32(0x69da80+28*t+12,L)
    for L,n in WAVES.items(): i32(0x6a34e8+4*(L-1),n)
    # sun: start 75, slower sky sun; waves about 35% stronger late in a level, 1/4 less time between them
    w(0x40b09b,struct.pack('<i',75),struct.pack('<i',50))
    w(0x413ba4,struct.pack('<i',625),struct.pack('<i',425))
    w(0x413bac,struct.pack('<i',1300),struct.pack('<i',950)); w(0x413bb1,struct.pack('<i',1300),struct.pack('<i',950))
    w(0x409749,struct.pack('<I',0x73333333),struct.pack('<I',0x55555556))
    w(0x4140ca,struct.pack('<i',1900),struct.pack('<i',2500))
    # debt nut: garlic seed stops diverting, gets 2500 hp
    w(0x52ba41,b'\xeb',b'\x75'); w(0x45e242,struct.pack('<i',2500),struct.pack('<i',400))
    # own saves and own text file; original ones stay untouched
    for va in (0x655d24,0x667d58,0x66908c+0x14,0x6690d4+0x14):
        pass
    for old,new in ((b'userdata',b'ovgrdata'),(b'LawnStrings.txt',b'OvrgStrings.txt')):
        p=0; n=0
        while (p:=bytes(d).find(old,p))>=0: d[p:p+len(old)]=new; n+=1; p+=1
        assert n==(4 if old==b'userdata' else 1),(old,n)
    # ---------- new code ----------
    cave=[0x651090]; END=0x652000
    def data(b):
        a=cave[0]; w(a,b,b'\0'*len(b)); cave[0]=(a+len(b)+15)&~15; assert cave[0]<END; return a
    def asm(s,a):
        e,_=ks.asm(s,a); return bytes(e)
    def hook(va,old,code):
        a=cave[0]; c=asm(code,a); assert a+len(c)<END; w(a,c,b'\0'*len(c)); cave[0]=(a+len(c)+15)&~15
        j=asm(f'jmp {a:#x}',va); assert len(j)==5<=len(old); w(va,j+b'\x90'*(len(old)-5),old); hooks[hex(va)]=hex(a)
    hooks={}
    perm=ORDER+[40]; inv=[0]*49
    for i,s in enumerate(ORDER): inv[s]=i
    for s in range(40,49): inv[s]=s
    P=data(struct.pack('<41i',*perm)); I=data(struct.pack('<49i',*inv))
    # award for a finished level
    hook(0x453ab3,bytes.fromhex('83f8287e05b828000000c3'),f'cmp eax,40; jle a; mov eax,40; a: mov eax,[eax*4+{P:#x}]; ret')
    # the same formula is inlined in the 'You got a new plant' screen and in the plant preloader
    hook(0x4066f0,bytes.fromhex('83ff287e05bf28000000'),f'cmp edi,40; jle a; mov edi,40; a: mov edi,[edi*4+{P:#x}]; jmp 0x4066fa')
    hook(0x439757,bytes.fromhex('83fe287e05be28000000'),f'cmp esi,40; jle a; mov esi,40; a: mov esi,[esi*4+{P:#x}]; jmp 0x439761')
    # random plant picks: draw a slot, then take the plant of that slot
    for va,old in ((0x423564,'e897be1800'),(0x485a37,'e8c4991200')):
        hook(va,bytes.fromhex(old),f'call 0x5af400; cmp eax,40; ja b; mov eax,[eax*4+{P:#x}]; b: jmp {va+5:#x}')
    # is a seed unlocked
    hook(0x453c1e,bytes.fromhex('3bd80f9cc05ec3'),f'''cmp ebx,48; ja plain; mov edx,[ebx*4+{I:#x}]; cmp edx,eax; jmp fin
      plain: cmp ebx,eax; fin: setl al; pop esi; ret''')
    # early levels have no seed chooser: fill the bar in the new unlock order too
    hook(0x40b8cc,bytes.fromhex('83caffe87ce20700'),f'push edi; mov edi,[edi*4+{P:#x}]; or edx,0xffffffff; call 0x489b50; pop edi; jmp 0x40b8d4')
    # lawn mowers only in adventure zone 1
    hook(0x40bcfa,bytes.fromhex('833b007419'),'''cmp dword ptr [ebx],0; je no; mov eax,[ebp+0x8c]; cmp dword ptr [eax+0x7f8],0; jne yes
      cmp dword ptr [ebp+0x5550],10; jg no; yes: jmp 0x40bcff; no: jmp 0x40bd18''')
    # Sapper: lethal damage starts his fuse instead of killing him
    hook(0x53178c,bytes.fromhex('8b4c2424518bc5'),'''cmp dword ptr [ebp+0x24],12; je hearse; cmp dword ptr [ebp+0x24],15; jne die; cmp byte ptr [ebp+0xba],0; je die
      mov eax,[ebp+0x28]; cmp eax,16; je hold; cmp eax,15; jne die
      mov dword ptr [ebp+0x68],0
      hold: mov dword ptr [ebp+0xc8],1; jmp 0x5317a9
      hearse: cmp byte ptr [ebp+0xbc],0; jne die; cmp byte ptr [ebp+0xb8],0; jne die
      pushad; mov byte ptr [ebp+0xbc],1; mov eax,[ebp+4]; push dword ptr [ebp+0x1c]; push 2; call 0x40ddc0
      test eax,eax; je hx; mov ecx,[ebp+8]; add ecx,50; mov [eax+8],ecx; fild dword ptr [eax+8]; fstp dword ptr [eax+0x2c]; hx: popad
      die: mov ecx,[esp+0x24]; push ecx; mov eax,ebp; jmp 0x531793''')
    # in play he loses his head first and then fades away, so the fuse has to start there too
    hook(0x529aa1,bytes.fromhex('80bbba00000000'),'''cmp byte ptr [ebx+0xba],0; je x; cmp dword ptr [ebx+0x24],15; jne go; mov eax,[ebx+0x28]; cmp eax,16; je x; cmp eax,15; jne go
      mov dword ptr [ebx+0x68],0; x: jmp 0x529edc; go: jmp 0x529aae''')
    # armor: bucket 1500, newspaper 300
    w(0x522925+6,struct.pack('<i',1500),struct.pack('<i',1100)); w(0x523377+6,struct.pack('<i',300),struct.pack('<i',150))
    # Editor (newspaper): rage gives 900 hp and freedom from chill
    hook(0x525d1e,bytes.fromhex('c745281f000000'),'''mov dword ptr [ebp+0x28],0x1f; mov dword ptr [ebp+0xc8],900; mov dword ptr [ebp+0xcc],900
      mov dword ptr [ebp+0xac],0; jmp 0x525d25''')
    hook(0x530953,bytes.fromhex('56578bf0e834100000'),'''push esi; push edi; mov esi,eax; cmp dword ptr [esi+0x24],5; jne n; cmp dword ptr [esi+0x28],0x1f; je 0x5309e9
      n: call 0x531990; jmp 0x53095c''')
    # bites: Editor x5, football and imp x3, swimmers x2; Thief steals; Thorn-nut pricks; Solar Pumpkin pays
    hook(0x52fcf0,bytes.fromhex('834640fc8b4e40'),'''mov eax,[ebp+0x24]; mov edx,4
      cmp eax,5; jne b1; cmp dword ptr [ebp+0x28],0x1f; jne b4; mov edx,20; jmp b4
      b1: cmp eax,7; je b2; cmp eax,24; jne b3; b2: mov edx,12; jmp b4
      b3: cmp eax,11; je b5; cmp eax,14; jne b4; b5: mov edx,8
      b4: mov eax,[esi+0x40]; mov ecx,eax; sub ecx,edx; mov [esi+0x40],ecx
      cmp dword ptr [esi+0x24],23; jne s1; cmp dword ptr [ebp+0xc8],20; jle s1; dec dword ptr [ebp+0xc8]
      s1: mov edx,ecx; sar eax,6; sar edx,6; cmp eax,edx; je done; mov eax,[ebp+4]
      cmp dword ptr [esi+0x24],30; jne s2; add dword ptr [eax+0x5560],5
      s2: cmp dword ptr [ebp+0x24],17; jne done; sub dword ptr [eax+0x5560],25; jns done; mov dword ptr [eax+0x5560],0
      done: jmp 0x52fcf7''')
    # eaten plant: debt nut takes 100 sun, Gardener turns the plant into a zombie
    hook(0x52fd54,bytes.fromhex('56e8567cf3ff'),'''pushad
      cmp dword ptr [esi+0x24],36; jne grow; mov eax,[ebp+4]; sub dword ptr [eax+0x5560],100; jns grow; mov dword ptr [eax+0x5560],0
      grow: cmp dword ptr [ebp+0x24],26; jne out; cmp byte ptr [ebp+0xb8],0; jne out
      mov eax,[esi+0x24]; xor ecx,ecx; cmp eax,16; je out; cmp eax,33; je out
      cmp eax,3; jne n1; mov ecx,27; n1: cmp eax,20; jne n2; mov ecx,28; n2: cmp eax,17; jne n3; mov ecx,30
      n3: cmp eax,23; jne n4; mov ecx,31; n4:
      mov ebx,[ebp+0x6c]; mov eax,[ebp+4]; push dword ptr [esi+0x1c]; push ecx; call 0x40ddc0
      test eax,eax; je out; mov ecx,[esi+8]; mov [eax+8],ecx; fild dword ptr [esi+8]; fstp dword ptr [eax+0x2c]
      out: popad; push esi; call 0x4679b0; jmp 0x52fd5a''')
    # Mirror: peas bounce back while the door holds; the door still takes the hit
    hook(0x46e000,bytes.fromhex('83ec145355'),'''test eax,eax; je go; cmp dword ptr [eax+0x24],6; jne go; cmp dword ptr [eax+0xd8],1; jne go
      cmp byte ptr [eax+0xb8],0; jne go; cmp dword ptr [ecx+0x5c],1; ja go; cmp dword ptr [ecx+0x58],0; jne go
      pushad; push 0; push 20; call 0x530bc0; popad
      mov dword ptr [ecx+0x5c],13; mov dword ptr [ecx+0x58],6; ret
      go: sub esp,0x14; push ebx; push ebp; jmp 0x46e005''')
    # Commander: every zombie in his row walks 30% faster
    K=data(struct.pack('<7f',1.3,1.8,0.8,1.4,1.5,1.0,1.6))
    hook(0x52ab16,bytes.fromhex('8bcee8c3130000'),f'''push ebx; push edi
      mov eax,[esi+0x24]; mov edx,{K+20:#x}
      cmp eax,2; jne w1; cmp dword ptr [esi+0xc4],0; jne w9; mov edx,{K+4:#x}; jmp w9
      w1: cmp eax,4; jne w2; cmp dword ptr [esi+0xc4],0; je w9; mov edx,{K+8:#x}; jmp w9
      w2: test eax,eax; jne w3; cmp dword ptr [esi+0xc8],180; jge w9; mov edx,{K+12:#x}; jmp w9
      w3: cmp eax,3; jne w4; cmp dword ptr [esi+0x28],13; jne w9; mov edx,{K+16:#x}; jmp w9
      w4: mov ecx,[esi+0x28]; cmp eax,18; jne w5; cmp ecx,20; jl w6; cmp ecx,28; jle w9; jmp w6
      w5: cmp eax,16; jne w9; cmp ecx,0x4b; jne w9; w6: mov edx,{K+24:#x}
      w9: fld dword ptr [esp+0x10]; fmul dword ptr [edx]; fstp dword ptr [esp+0x10]
      mov edx,[esi+4]; mov edi,[edx+0x90]; mov ebx,[edx+0x94]
      next: dec ebx; js nope; cmp word ptr [edi+0x15a],0; je skip; cmp byte ptr [edi+0xec],0; jne skip
      cmp byte ptr [edi+0xb8],0; jne skip; cmp dword ptr [edi+0xc8],0; jle skip
      mov ecx,[edi+0x1c]; cmp ecx,[esi+0x1c]; jne skip
      cmp dword ptr [edi+0x24],8; jne flag; cmp edi,esi; je skip; test byte ptr [esi+0x60],7; jne skip
      mov ecx,[esi+0xc8]; test ecx,ecx; jle skip; cmp ecx,[esi+0xcc]; jge skip; inc dword ptr [esi+0xc8]; jmp skip
      flag: cmp dword ptr [edi+0x24],1; jne skip
      fld dword ptr [esp+0x10]; fmul dword ptr [{K:#x}]; fstp dword ptr [esp+0x10]; jmp nope
      skip: add edi,0x15c; jmp next
      nope: pop edi; pop ebx; mov ecx,esi; call 0x52bee0; jmp 0x52ab1d''')
    # Gargantuar throws the imp after losing a quarter of his health, not half
    hook(0x5271f4,bytes.fromhex('8b83cc000000992bc2d1f8'),'mov eax,[ebx+0xcc]; lea eax,[eax+eax*2]; sar eax,2; jmp 0x5271ff')
    # Undertaker (catapult) aims at the most expensive plant in the lane, the old rule breaks ties
    hook(0x525935,bytes.fromhex('85db74088b48283b4b287d68'),'''test ebx,ebx; je go; imul ecx,edx,36; mov ecx,[ecx+0x69f2c0]; mov esi,[ebx+0x24]; imul esi,esi,36
      cmp ecx,[esi+0x69f2c0]; jg go; jl no; mov ecx,[eax+0x28]; cmp ecx,[ebx+0x28]; jge no; go: jmp 0x525941; no: jmp 0x5259a9''')
    # balloons come in pairs, the second one in a row of its own
    hook(0x413056,bytes.fromhex('568bc7e862adffff'),'''push esi; mov eax,edi; call 0x40ddc0; cmp esi,16; jne e
      push 16; mov eax,edi; call 0x40dc50; push eax; push 16; mov eax,edi; call 0x40ddc0; e: jmp 0x41305e''')
    # Grave robber (bungee) also takes 50 sun when he leaves with a plant
    hook(0x524dca,bytes.fromhex('c7863401000002000000'),'''mov dword ptr [esi+0x134],2; mov eax,[edi+4]; sub dword ptr [eax+0x5560],50; jns e
      mov dword ptr [eax+0x5560],0; e: jmp 0x524dd4''')
    # sun collects itself a second after it appears, through the same routine as a click
    hook(0x43158f,bytes.fromhex('750853e829f5ffff'),'''jne got; mov eax,[ebx+0x58]; cmp eax,4; jl fall; cmp eax,6; jg fall; cmp dword ptr [ebx+0x4c],100; jl fall
      mov ecx,ebx; call 0x432060; jmp 0x4315a0; fall: push ebx; call 0x430ac0; jmp 0x4315a0; got: jmp 0x431599''')
    # ---------- plants: the promised small changes
    w(0x45e34e,struct.pack('<i',1000),struct.pack('<i',1500))                     # potato mine arms in 10 s
    for va in (0x45e3f1,0x45e420): w(va,struct.pack('<i',8000),struct.pack('<i',12000))  # sun-shroom grows up sooner
    for va in (0x46163a,0x462297): w(va,struct.pack('<i',1100),struct.pack('<i',1500))   # magnet-shroom digests faster
    w(0x5309c7,struct.pack('<i',700),struct.pack('<i',1000)); w(0x5309ce,struct.pack('<i',2600),struct.pack('<i',2000))  # snow pea / ice-shroom slow
    w(0x45f1e1,struct.pack('<i',6),struct.pack('<i',4))                           # butter: 1 in 6
    w(0x466887,struct.pack('<i',24000),struct.pack('<i',18000))                   # doom crater stays for 4 minutes
    for t,(v,o) in {2:(50,40),8:(30,20)}.items(): w(0x69f1c8+12*t,struct.pack('<i',v),struct.pack('<i',o))   # cabbage, spikes
    for t,(v,o) in {29:(120,150),39:(340,300),44:(340,300)}.items(): w(0x69f2b0+36*t+28,struct.pack('<i',v),struct.pack('<i',o))
    hook(0x45e736,bytes.fromhex('8b1383baf807000027'),"""mov edx,[ebx+0x24]; cmp edx,1; je weak; cmp edx,42; jne o; weak: mov dword ptr [ebx+0x40],200
      o: mov edx,[ebx]; cmp dword ptr [edx+0x7f8],0x27; jmp 0x45e73f""")
    # Gravedigger puts his ladder up twice as fast
    F=data(struct.pack('<f',48.0)); w(0x52a9a1,struct.pack('<I',F),bytes.fromhex('38966700'))
    # ---------- Zomboss 2.0
    w(0x523624,struct.pack('<i',50000),struct.pack('<i',40000))
    w(0x534dc4,struct.pack('<i',1500),struct.pack('<i',3500)); w(0x534dd7,struct.pack('<i',4),struct.pack('<i',2)); w(0x534de5,struct.pack('<i',5),struct.pack('<i',4))
    w(0x69de1c,struct.pack('<12i',4,5,7,6,15,21,12,22,26,18,1,23),struct.pack('<12i',2,4,7,3,15,21,12,22,18,5,6,23))
    # each lost third: burns the dearest plant, calls guards
    hook(0x536277,bytes.fromhex('89872c01000083f8018bc7'),"""mov [edi+0x12c],eax; pushad; mov esi,[edi+4]; mov ebx,eax; xor ebp,ebp; mov ecx,[esi+0xac]; mov edx,[esi+0xb0]; push -1
      lp: dec edx; js fin; cmp word ptr [ecx+0x14a],0; je nx; cmp byte ptr [ecx+0x141],0; jne nx; cmp byte ptr [ecx+0x142],0; jne nx
      cmp dword ptr [ecx+0x134],0; jne nx; imul eax,[ecx+0x24],36; mov eax,[eax+0x69f2c0]; cmp eax,[esp]; jle nx; mov [esp],eax; mov ebp,ecx
      nx: add ecx,0x14c; jmp lp
      fin: pop eax; test ebp,ebp; je g; push ebp; call 0x4679b0
      g: mov edi,5; cmp ebx,2; jne g2; mov edi,23
      g2: push edi; mov eax,esi; call 0x40dc50; push eax; push edi; mov eax,esi; call 0x40ddc0
      push 1; mov eax,esi; call 0x40dc50; push eax; push 1; mov eax,esi; call 0x40ddc0
      popad; cmp eax,1; mov eax,edi; jmp 0x536282""")
    # and his clocks run faster: x1.5 after the first third, x2 after the second
    tick=' '.join(f'n{k}: cmp dword ptr [edi+{o:#x}],1; jle n{k+1}; dec dword ptr [edi+{o:#x}];' for k,o in enumerate((0x114,0x134,0x138,0x13c)))
    hook(0x5361ae,bytes.fromhex('8b8714010000'),f"""mov ecx,[edi+0x12c]; test ecx,ecx; jle n4; cmp ecx,2; jge n0; test byte ptr [edi+0x60],1; jne n4
      {tick} n4: mov eax,[edi+0x114]; jmp 0x5361b4""")
    # Blood sunflower: two suns each time, loses 75 of 300 hp
    hook(0x45faf5,bytes.fromhex('83f8267528'),'''cmp eax,0x26; jne 0x45fb22
      push 2; push 4; push dword ptr [edi+0xc]; push dword ptr [edi+8]; mov ecx,[edi+4]; call 0x40cb10
      push 2; push 4; push dword ptr [edi+0xc]; push dword ptr [edi+8]; mov ecx,[edi+4]; call 0x40cb10
      sub dword ptr [edi+0x40],75; jg 0x45fb22; push edi; call 0x4679b0; jmp 0x45fb64''')
    # Overheated pea: speeds up while firing forward, then cools for 10 seconds
    hook(0x45f8e4,bytes.fromhex('83f81c75046a01eb24'),'''cmp eax,0x1c; jne 0x45f8ed; push 0; push dword ptr [esi+0x1c]; mov eax,esi; call 0x45ef10
      test al,al; je cool; sub dword ptr [esi+0x5c],10; cmp dword ptr [esi+0x5c],50; jge end
      mov dword ptr [esi+0x58],1000; cool: mov dword ptr [esi+0x5c],150; end: jmp 0x45f91c''')
    # .text virtual size now covers the new code
    pe=struct.unpack_from('<I',d,0x3c)[0]; so=pe+24+struct.unpack_from('<H',d,pe+20)[0]
    struct.pack_into('<I',d,so+8,0x251000)
    return bytes(d),hooks,cave[0]

TEXT={'INTRO_PRESENTS':'Game by PopCap. Mod by Sunless Team','NEWSPAPER_ZOMBIE':'Editor Zombie','TALL_NUT':'Thorn-nut','TALL_NUT_TOOLTIP':'Tall wall that wounds whoever bites it','PUMPKIN':'Solar Pumpkin','PUMPKIN_TOOLTIP':'Protects a plant and pays sun while it is eaten','SCREEN_DOOR_ZOMBIE':'Mirror Zombie','JACK_IN_THE_BOX_ZOMBIE':'Sapper Zombie','BUNGEE_ZOMBIE':'Grave Robber Zombie','LADDER_ZOMBIE':'Gravedigger Zombie','CATAPULT_ZOMBIE':'Undertaker Zombie','ZOMBONI':'Ice Hearse','DIGGER_ZOMBIE':'Thief Zombie','FLAG_ZOMBIE':'Commander Zombie',
 'MARIGOLD':'Blood Sunflower','MARIGOLD_TOOLTIP':'Double sun, but withers after four harvests',
 'SPLIT_PEA':'Overheated Pea','SPLIT_PEA_TOOLTIP':'Fires faster and faster, then has to cool down',
 'GARLIC':'Debt-nut','GARLIC_TOOLTIP':'Free wall. If it gets eaten, you lose 100 sun'}
DESC={'BOSS_DESCRIPTION':'Calls zombies from every zone. Each time he loses a third of his health he burns your most expensive plant, calls guards and speeds up.',
 'LADDER_ZOMBIE_DESCRIPTION':'Puts his bone ladder up twice as fast.',
 'BUNGEE_ZOMBIE_DESCRIPTION':'Steals a plant and 50 sun in one visit.','CATAPULT_ZOMBIE_DESCRIPTION':'Throws skulls at the most expensive plant in the lane.',
 'ZOMBONI_DESCRIPTION':'Leaves ice behind. Wreck it and the passenger gets out. Burn it or puncture it instead.',
 'GARGANTUAR_DESCRIPTION':'Throws his imp much sooner: a quarter of his health is enough.',
 'POGO_ZOMBIE_DESCRIPTION':'Take away his pogo stick and he starts to run.','BALLOON_ZOMBIE_DESCRIPTION':'Never flies alone. Runs once his balloon is gone.',
 'NEWSPAPER_ZOMBIE_DESCRIPTION':'Ruin his paper and he gets 900 health, ignores cold and eats five times faster. Crush him before that.',
 'CONEHEAD_ZOMBIE_DESCRIPTION':'Without the cone he breaks into a run.','BUCKETHEAD_ZOMBIE_DESCRIPTION':'A tougher bucket, a slower walk.',
 'POLE_VAULTING_ZOMBIE_DESCRIPTION':'After the jump he keeps running.','FOOTBALL_ZOMBIE_DESCRIPTION':'Tears plants apart three times faster.',
 'DANCING_ZOMBIE_DESCRIPTION':'His rhythm heals every zombie in his lane.','TALL_NUT_DESCRIPTION':'Thorn-nut wounds whoever bites it, straight through armor.',
 'PUMPKIN_DESCRIPTION':'Solar Pumpkin gives a little sun each time a chunk is bitten off.','SCREEN_DOOR_ZOMBIE_DESCRIPTION':'His polished door sends peas straight back at your plants.',
 'JACK_IN_THE_BOX_ZOMBIE_DESCRIPTION':'Shoot him down and his fuse starts. Keep your distance.',
 'DIGGER_ZOMBIE_DESCRIPTION':'Tunnels in from behind and steals sun with every few bites.',
 'FLAG_ZOMBIE_DESCRIPTION':'Every zombie in his lane walks faster while he stands.',
 'MARIGOLD_DESCRIPTION':'Blood Sunflower gives double sun and pays for it with its life.',
 'SPLIT_PEA_DESCRIPTION':'Overheated Pea speeds up as it fires, then shuts down for ten seconds.',
 'GARLIC_DESCRIPTION':'Debt-nut costs nothing. Losing it costs 100 sun.'}
def strings(raw):
    nl=b'\r\n' if b'\r\n' in raw else b'\n'; L=raw.split(nl); out=[]; i=0; done=set()
    while i<len(L):
        out.append(L[i]); k=L[i].strip()[1:-1].decode('latin1') if L[i].startswith(b'[') else None; i+=1
        if k in TEXT or k in DESC:
            new=TEXT.get(k) or DESC[k]; out.append(new.encode('latin1')); done.add(k)
            while i<len(L) and not L[i].startswith(b'['): i+=1
            out.append(b'')
    assert done==set(TEXT)|set(DESC),(set(TEXT)|set(DESC))-done
    return nl.join(out)
if __name__=='__main__':
    exe,txt,out=sys.argv[1:4]
    d,h,end=build(open(exe,'rb').read()); os.makedirs(out+'/properties',exist_ok=True)
    open(out+'/PvZ Overgrave.exe','wb').write(d); open(out+'/properties/OvrgStrings.txt','wb').write(strings(open(txt,'rb').read()))
    print('hooks',h,'code end',hex(end)); print('sha256',hashlib.sha256(d).hexdigest())
