"""Clang-only bounded object-type corroboration; no legacy trace_handles dependency."""
from __future__ import annotations
import ctypes as C
import os
from clang_q2c04c_handle_identity import Observer,diff

class UnicodeString(C.Structure):
    _fields_=[('length',C.c_uint16),('maximum',C.c_uint16),('buffer',C.c_void_p)]

def decode_type(buf,returned):
    size=C.sizeof(buf)
    base=C.addressof(buf)
    if not C.sizeof(UnicodeString)<=returned<=size:
        raise ValueError('return length')
    u=UnicodeString.from_buffer(buf)
    if not 0<u.length<=u.maximum<=512 or u.length%2 or u.maximum%2 or not u.buffer:
        raise ValueError('string lengths')
    if not base+C.sizeof(UnicodeString)<=u.buffer<=base+returned-u.length:
        raise ValueError('string pointer outside response')
    label=C.string_at(u.buffer,u.length).decode('utf-16-le')
    if not label.isprintable() or not 0<len(label)<=128:
        raise ValueError('type label')
    return label

class TypeQuery:
    def __init__(self):
        if os.name!='nt' or C.sizeof(UnicodeString)!=16:
            raise RuntimeError('Windows x64 only')
        self.dll=C.WinDLL('ntdll',use_last_error=True)
        self.query=self.dll.NtQueryObject
        self.query.restype=C.c_int32
        self.query.argtypes=[C.c_void_p,C.c_uint32,C.c_void_p,C.c_uint32,C.POINTER(C.c_uint32)]
    def type(self,handle):
        if not isinstance(handle,int) or handle<=0:
            raise ValueError('invalid handle value')
        buf=C.create_string_buffer(4096)
        returned=C.c_uint32()
        status=self.query(handle,2,buf,len(buf),C.byref(returned))
        result={'handle':handle,'ntstatus':f'{status & 0xffffffff:08x}',
                'returned':returned.value,'type':None}
        if status==0:
            result['type']=decode_type(buf,returned.value)
        return result
