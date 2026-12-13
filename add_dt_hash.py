import struct,sys
def sysv_hash(name):
    h=0
    for c in name.encode():
        h=(h<<4)+c
        g=h&0xf0000000
        if g: h^=g>>24
        h&=~g
    return h&0xffffffff
for path in sys.argv[1:]:
    data=bytearray(open(path,'rb').read())
    is64=data[4]==2
    if is64:
        e_phoff=struct.unpack_from('<Q',data,32)[0]; e_phentsize,e_phnum=struct.unpack_from('<HH',data,54)
    else:
        e_phoff=struct.unpack_from('<I',data,28)[0]; e_phentsize,e_phnum=struct.unpack_from('<HH',data,42)
    loads=[]; dyn=None
    for i in range(e_phnum):
        o=e_phoff+i*e_phentsize
        if is64:
            p_type,p_flags=struct.unpack_from('<II',data,o); p_offset,p_vaddr,p_paddr,p_filesz,p_memsz,p_align=struct.unpack_from('<QQQQQQ',data,o+8)
        else:
            p_type,p_offset,p_vaddr,p_paddr,p_filesz,p_memsz,p_flags,p_align=struct.unpack_from('<IIIIIIII',data,o)
        if p_type==1: loads.append((o,p_offset,p_vaddr,p_filesz,p_memsz))
        if p_type==2: dyn=(p_offset,p_filesz)
    # dynamic entries
    symtab=strtab=gnu=None; gnu_entry=None
    entsz=16 if is64 else 8
    for j in range(dyn[1]//entsz):
        o=dyn[0]+j*entsz
        if is64: tag,val=struct.unpack_from('<qQ',data,o)
        else: tag,val=struct.unpack_from('<iI',data,o)
        if tag==6: symtab=val
        if tag==5: strtab=val
        if tag==0x6ffffef5: gnu=val; gnu_entry=o
    # vaddr to offset via loads
    def v2o(v):
        for _,off,va,fs,ms in loads:
            if va<=v<va+fs: return off+(v-va)
        raise Exception(hex(v))
    sym_off=v2o(symtab); str_off=v2o(strtab)
    # symbol count from gnu hash header: nbuckets, symoffset, bloom_size, bloom_shift
    gh=v2o(gnu); nbuckets,symoffset,bloom_size,bloom_shift=struct.unpack_from('<IIII',data,gh)
    buckets_off=gh+16+bloom_size*(8 if is64 else 4)
    maxsym=symoffset
    for i in range(nbuckets):
        b=struct.unpack_from('<I',data,buckets_off+i*4)[0]
        if b>maxsym: maxsym=b
    chain_off=buckets_off+nbuckets*4
    if maxsym>=symoffset:
        idx=maxsym-symoffset
        while True:
            h=struct.unpack_from('<I',data,chain_off+idx*4)[0]; idx+=1
            if h&1: break
        nsyms=symoffset+idx
    else: nsyms=symoffset
    print(path,'nsyms',nsyms)
    names=[]
    symentsz=24 if is64 else 16
    for i in range(nsyms):
        o=sym_off+i*symentsz
        name_idx=struct.unpack_from('<I',data,o)[0]
        end=data.index(b'\0',str_off+name_idx)
        names.append(data[str_off+name_idx:end].decode())
    nbucket=64
    buckets=[0]*nbucket; chains=[0]*nsyms
    for i in range(nsyms-1,0,-1):
        b=sysv_hash(names[i])%nbucket
        chains[i]=buckets[b]; buckets[b]=i
    table=struct.pack('<II',nbucket,nsyms)+struct.pack('<%dI'%nbucket,*buckets)+struct.pack('<%dI'%nsyms,*chains)
    # append aligned to last load
    last=max(loads,key=lambda x:x[1]+x[3])
    o,off,va,fs,ms=last
    file_end=off+fs
    # pad data to file_end if needed (should equal len or less)
    if len(data)<file_end: data.extend(b'\0'*(file_end-len(data)))
    # align append offset 4
    pad=(4-(file_end%4))%4
    # we extend filesz by pad+len(table); vaddr of table
    table_vaddr=va+fs+pad
    pad=(4-(len(data)%4))%4
    table_vaddr=va+(len(data)-off)+pad
    data.extend(b'\0'*pad+table)
    new_fs=(len(data)-off); new_ms=max(ms,new_fs)
    if is64:
        struct.pack_into('<Q',data,o+32,new_fs); struct.pack_into('<Q',data,o+40,new_ms)
        struct.pack_into('<qQ',data,gnu_entry,4,table_vaddr)
    else:
        struct.pack_into('<I',data,o+16,new_fs); struct.pack_into('<I',data,o+20,new_ms)
        struct.pack_into('<iI',data,gnu_entry,4,table_vaddr)
    open(path,'wb').write(data)
    print('hash vaddr',hex(table_vaddr),'size',len(table))
