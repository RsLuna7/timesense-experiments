"""Start suspended so even an immediate grandchild belongs to this job."""
import ctypes as c
from ctypes import wintypes as w
import subprocess

kernel=c.WinDLL('kernel32',use_last_error=True)
H=w.HANDLE
def api(name,types,ret=w.BOOL,lib=kernel):
    f=getattr(lib,name)
    f.argtypes=types
    f.restype=ret
    return f

create=api('CreateJobObjectW',[H,w.LPCWSTR],H)
assign=api('AssignProcessToJobObject',[H,H])
configure=api('SetInformationJobObject',[H,c.c_int,H,w.DWORD])
terminate=api('TerminateJobObject',[H,w.UINT])
close=api('CloseHandle',[H])
resume=api('NtResumeProcess',[H],c.c_long,c.WinDLL('ntdll'))
class Limits(c.Structure):
    _fields_=[('times',c.c_longlong*2),('flags',w.DWORD),('min',c.c_size_t),
              ('max',c.c_size_t),('count',w.DWORD),('mask',c.c_size_t),
              ('priority',w.DWORD),('schedule',w.DWORD)]
class Extended(c.Structure):
    _fields_=[('basic',Limits),('io',c.c_uint64*6),('memory',c.c_size_t*4)]

class Tree:
    def __enter__(self):
        self.h=create(None,None)
        info=Extended()
        info.basic.flags=0x2000
        if not self.h or not configure(self.h,9,c.byref(info),c.sizeof(info)):
            err=c.WinError(c.get_last_error())
            if self.h: close(self.h)
            raise err
        return self

    def start(self,cmd,**kwargs):
        p=subprocess.Popen(cmd,creationflags=4,**kwargs)
        try:
            if not assign(self.h,int(p._handle)):
                raise c.WinError(c.get_last_error())
            if resume(int(p._handle)):
                raise RuntimeError('resume failed')
            return p
        except BaseException:
            p.kill()
            p.wait()
            raise

    def __exit__(self,*args):
        terminate(self.h,1)
        close(self.h)
