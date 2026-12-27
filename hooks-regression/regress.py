"""Each fix the release claims, and git flows, with real pre-commit and prek. Prints one row per case with old | main | pr356."""
import json,os,re,subprocess,sys,tempfile,shutil,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
SRC="https://github.com/cpp-linter/cpp-linter-hooks"; T=""
sys.stdout.reconfigure(encoding="utf-8")
TMP=os.path.realpath(tempfile.gettempdir())+"/w"; os.makedirs(TMP,exist_ok=True)
REV={"old":"01c8ef31dac019580f6d67fa5eba8b843e6093df","main":"8dc4e357d4b7be0424968bac89f9ce592813e0dc","new":"a4069b87c087bc9e310bcd70f0e47b75cc941add"}
class R:
    def __init__(s,ver,runner):
        s.top=tempfile.mkdtemp(dir=TMP); s.d=s.top+"/repo"; os.mkdir(s.d); s.ver,s.runner=ver,runner
        s.env={k:v for k,v in os.environ.items() if k not in("CI",)}; s.env.update(PRE_COMMIT_COLOR="never",GIT_CONFIG_GLOBAL=TMP+"/gc")
        s.g("init","-q","-b","main")
    def w(s,p,t): p=Path(s.d,p); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(t,encoding="utf-8")
    def r(s,p): return Path(s.d,p).read_text(encoding="utf-8")
    def g(s,*a,ok=True,**k): 
        x=subprocess.run(["git",*a],cwd=k.pop("cwd",s.d),env={**s.env,**k},capture_output=True,encoding="utf-8",errors="replace")
        if ok and x.returncode: raise RuntimeError(a,x.stderr)
        return re.sub(r"^  ","",x.stdout+x.stderr,flags=re.M) if not ok else x.stdout
    def cfg(s,tidy=None,fmt=None,extra=""):
        t=f"repos:\n- repo: {SRC}\n  rev: {REV[s.ver]}\n  hooks:\n"
        if fmt is not None: t+=f"  - id: clang-format\n    args: {json.dumps(fmt)}\n"
        if tidy is not None: t+=f"  - id: clang-tidy\n    args: {json.dumps(tidy)}\n"
        s.w(".pre-commit-config.yaml",t+extra)
    def db(s,files,flags="-Iinc",cc="clang++",d="build"):
        s.w(".gitignore","build/\n")
        s.w(d+"/compile_commands.json",json.dumps([{"directory":s.d,"file":f,"arguments":[cc,*flags.split(),"-c",f]} for f in files]))
    def base(s): s.g("add","-A"); s.g("commit","-qm","base","--no-verify")
    def install(s,*a): subprocess.run([T+s.runner,"install",*a],cwd=s.d,env=s.env,check=True,capture_output=True)
    def run(s,*a,**e):
        x=subprocess.run([T+s.runner,"run",*a],cwd=s.d,env={**s.env,**e},capture_output=True,encoding="utf-8",errors="replace"); s.rc=x.returncode
        return re.sub(r"^  ","",x.stdout+x.stderr,flags=re.M)
def warns(o):
    o=o.replace("\\","/"); return sorted({re.sub(r"^(.*/repo/|\./)","",a)+" "+b for a,b in re.findall(r"^(\S.*?):\d+:\d+: (?:warning|error): .*\[([\w.-]+)",o,re.M)})
def st(o): return dict(re.findall(r"^(clang-\w+)\.+(\w+)",o,re.M))
NULL="Checks: '-*,modernize-use-nullptr'\nHeaderFilterRegex: '.*'\n"
C={}
def case(f): C[f.__name__]=f; return f
@case
def c346_two_configs(s):
    s.w(".clang-tidy","Checks: '-*,bugprone-integer-division'\n"); s.w("z/.clang-tidy","Checks: '-*,modernize-use-nullptr'\n"); s.cfg([])
    s.w("a.cpp","int x;\n"); s.w("z/b.cpp","int y;\n"); s.db(["a.cpp","z/b.cpp"]); s.base()
    s.w("a.cpp","int x;\ndouble f(int i){ return i/2; }\n"); s.w("z/b.cpp","int y;\nint *p=0;\n"); s.g("add","-A")
    o=s.run(); return st(o),warns(o)
@case
def c346_header_needs_includer_jobs2(s):
    s.w(".clang-tidy",NULL); s.cfg(["--jobs=2"]); s.w("inc/h.h","#pragma once\n")
    for n in "ab": s.w(n+".cpp",'#define ON\n#include "h.h"\nint %s;\n'%n)
    s.db(["a.cpp","b.cpp"]); s.base()
    s.w("inc/h.h","#pragma once\n#ifdef ON\ninline int *q(){ return 0; }\n#endif\n")
    for n in "ab": s.w(n+".cpp",'#define ON\n#include "h.h"\nint %s=1;\n'%n)
    s.g("add","-A"); o=s.run(); return st(o),warns(o),"shown %d times"%o.count("h.h:3:")
def fmtcase(s,tidy):
    s.w(".clang-tidy","Checks: '-*,readability-braces-around-statements'\n"); s.w(".clang-format","BasedOnStyle: LLVM\n"); s.cfg(tidy,["--style=file"])
    s.w("a.cpp","int g(int a) {\n  if (a)\n    return 1;\n  return 0;\n}\n"); s.db(["a.cpp"]); s.base()
    s.w("a.cpp",s.r("a.cpp")+"int   h() { return 0; }\n"); s.g("add","-A"); o=s.run(); return st(o),warns(o),"old code rewritten" if "if (a) {" in s.r("a.cpp") else "old code kept"
@case
def c349_after_clang_format(s): return fmtcase(s,[])
@case
def c349_with_fix(s): return fmtcase(s,["--fix"])
@case
def c351_large_fix(s):
    n,m=60,250; s.w(".clang-tidy",NULL); s.cfg(["--fix"]); b=lambda i:["int v%d_%d;"%(i,j) for j in range(2*m)]
    for i in range(n): s.w(f"src/file_{i}.cpp","\n".join(b(i))+"\n")
    s.db([f"src/file_{i}.cpp" for i in range(n)]); s.base()
    for i in range(n):
        l=b(i); l[::2]=["int *p%d_%d = 0;"%(i,j) for j in range(m)]; s.w(f"src/file_{i}.cpp","\n".join(l)+"\n")
    s.g("add","-A"); o=s.run(); return st(o),"fixes=%d of %d"%(sum(s.r(f"src/file_{i}.cpp").count("nullptr") for i in range(n)),n*m),"too long" if "too long" in o else ""
@case
def c351_entry_without_command(s):
    s.w(".clang-tidy",NULL); s.cfg([]); s.w("a.cpp","int a;\n"); s.db(["a.cpp"],"-fmodules-ts -fno-gnu-unique -Iinc","g++")
    e=json.loads(s.r("build/compile_commands.json"))+[{"directory":s.d,"file":"b.cpp","command":""}]; s.w("build/compile_commands.json",json.dumps(e)); s.base()
    s.w("a.cpp","int a;\nint *p=0;\n"); s.g("add","-A"); o=s.run(); return st(o),warns(o),o.count("unknown argument")
@case
def c343_fix_shared_header(s):
    N=16; s.w(".clang-tidy","Checks: '-*,modernize-use-override'\nHeaderFilterRegex: '.*'\n"); s.cfg(["--fix"])
    h="#pragma once\nstruct B{ virtual ~B(); %s};\n"%" ".join(f"virtual void m{i}();" for i in range(11))+"".join(f"// filler {i} {'x'*60}\n" for i in range(170))+"struct D:B{\n"+"".join(f"  virtual void m{i}();\n" for i in range(11))+"};\n"
    s.w("inc/h.h",h)
    for i in range(N): s.w(f"f{i}.cpp",f'#include "h.h"\nint f{i};\n')
    s.db([f"f{i}.cpp" for i in range(N)]); s.base(); o=s.run("--all-files"); x=s.r("inc/h.h")
    good=all(f"void m{i}() override;" in x for i in range(11)); return st(o),"header "+("clean" if good and x.count("override")==11 else "BROKEN")
@case
def c343_header_filter(s):
    s.w(".clang-tidy","Checks: '-*,modernize-use-nullptr'\n"); s.cfg(["-header-filter=.*\\.h"]); s.w("inc/h.h","#pragma once\n"); s.w("a.cpp",'#include "h.h"\n'); s.db(["a.cpp"]); s.base()
    s.w("inc/h.h","#pragma once\ninline int*q(){return 0;}\n"); s.w("a.cpp",'#include "h.h"\nint *p=0;\n'); s.g("add","-A"); o=s.run(); return st(o),warns(o)
@case
def c344_real_gcc_cmake_cxx20_pch(s):
    s.w(".clang-tidy",NULL); s.cfg([]); s.w("CMakeLists.txt","cmake_minimum_required(VERSION 3.28)\nproject(p CXX)\nset(CMAKE_CXX_STANDARD 20)\nset(CMAKE_EXPORT_COMPILE_COMMANDS ON)\nadd_library(a a.cpp)\ntarget_compile_options(a PRIVATE -Werror -Wall -fno-gnu-unique -fconserve-stack)\ntarget_precompile_headers(a PRIVATE <vector>)\n")
    s.w("a.cpp","#include <vector>\nint a(){ std::vector<int> v; return (int)v.size(); }\n"); s.w(".gitignore","build/\n")
    b=subprocess.run("cmake -S . -B build -G Ninja -DCMAKE_CXX_COMPILER=g++ && cmake --build build",shell=True,cwd=s.d,capture_output=True,encoding="utf-8",errors="replace")
    if b.returncode: return "cmake failed"
    s.base(); s.w("a.cpp",s.r("a.cpp")+"int *p=0;\n"); s.g("add","-A"); o=s.run(); w=warns(o); s.w("a.cpp",s.r("a.cpp").replace("p=0","p=nullptr")); s.g("add","-A"); o2=s.run(); return st(o),w,"clean code:",st(o2)
def simple(s,tidy=(),fmt=None):
    s.w(".clang-tidy",NULL); s.w(".clang-format","BasedOnStyle: LLVM\n"); s.cfg(list(tidy),fmt)
    s.w("a.cpp","int *o = 0;\nint a;\nint b;\n"); s.db(["a.cpp","n.cpp","sub/c.cpp"]); s.base()
@case
def f_commit_fails_then_passes(s):
    simple(s); s.install(); s.w("a.cpp",s.r("a.cpp")+"int *n = 0;\n"); s.g("add","-A"); o=s.g("commit","-m","x",ok=False); s.w("a.cpp",s.r("a.cpp").replace("n = 0","n = nullptr")); s.g("add","-A"); o2=s.g("commit","-m","x",ok=False); return st(o),warns(o),o.count("a.cpp:"),st(o2),s.g("log","--oneline").count("\n")
@case
def f_commit_path_and_a(s):
    simple(s); s.install(); s.w("a.cpp",s.r("a.cpp")+"int *n = 0;\n"); o=s.g("commit","-m","x","a.cpp",ok=False); o2=s.g("commit","-am","x",ok=False); return st(o),warns(o),st(o2),warns(o2)
@case
def f_partly_staged(s):
    simple(s); s.install(); s.w("a.cpp",s.r("a.cpp").replace("int a;","int a = 1;")); s.g("add","-A"); s.w("a.cpp",s.r("a.cpp")+"int *unstaged = 0;\n"); o=s.g("commit","-m","x",ok=False); return st(o),warns(o),"unstaged kept" if "unstaged" in s.r("a.cpp") else "LOST"
@case
def f_amend_merge_rename(s):
    simple(s); s.install(); s.g("checkout","-qb","t"); s.w("n.cpp","int *n = 0;\n"); s.g("add","-A"); s.g("commit","-qm","n","--no-verify"); s.g("checkout","-q","main"); s.w("k.txt","k"); s.g("add","-A"); s.g("commit","-qm","k","--no-verify")
    s.g("merge","--no-ff","--no-commit","t",ok=False); o=s.g("commit","-m","m",ok=False); s.g("merge","--abort",ok=False); s.g("reset","-q","--hard","main"); s.g("mv","a.cpp","sub.cpp"); o2=s.g("commit","-m","mv",ok=False); return st(o),warns(o),"rename",st(o2),warns(o2)
@case
def f_pre_push(s):
    simple(s); subprocess.run(["git","init","-q","--bare",s.top+"/up"],check=True); s.g("remote","add","origin",s.top+"/up"); s.g("push","-q","origin","main"); s.install("--hook-type","pre-push")
    s.w(".pre-commit-config.yaml",s.r(".pre-commit-config.yaml").replace("  - id: clang-tidy\n","  - id: clang-tidy\n    stages: [pre-push]\n")); s.w("a.cpp",s.r("a.cpp")+"int *n = 0;\n"); s.g("add","-A"); s.g("commit","-qm","x","--no-verify"); o=s.g("push","origin","main",ok=False); return st(o),warns(o),o.count("a.cpp:")
@case
def f_from_ref(s):
    simple(s); s.w("a.cpp",s.r("a.cpp")+"int *n = 0;\n"); s.g("add","-A"); s.g("commit","-qm","x","--no-verify"); o=s.run("--from-ref","HEAD~1","--to-ref","HEAD",CI="true"); return st(o),warns(o),o.count("a.cpp:")
@case
def f_worktree(s):
    simple(s); s.install(); s.g("worktree","add","-q",s.top+"/wt","-b","w"); s.d=s.top+"/wt"; s.db(["a.cpp"]); s.w("a.cpp",s.r("a.cpp")+"int *n = 0;\n"); s.g("add","a.cpp"); o=s.g("commit","-m","x",ok=False); return st(o),[re.sub(".*/wt/","",w) for w in warns(o)],o.count("a.cpp:")
@case
def f_first_commit(s):
    s.w(".clang-tidy",NULL); s.w(".clang-format","BasedOnStyle: LLVM\n"); s.cfg([],["--style=file"]); s.w("a.cpp","int  *n = 0;\n"); s.db(["a.cpp"]); s.install(); s.g("add","-A"); o=s.g("commit","-m","x",ok=False); return st(o),warns(o)
@case
def f_from_subfolder(s):
    simple(s); s.install(); s.w("sub/c.cpp","int *n = 0;\n"); s.g("add","-A"); o=s.g("commit","-m","x",ok=False,cwd=s.d+"/sub"); return st(o),warns(o)
@case
def fmt_plain(s): simple(s,fmt=["--style=file"]); s.w("a.cpp","int *o = 0;\nint   a;\nint b;\n"); s.g("add","-A"); o=s.run("clang-format"); return st(o),s.r("a.cpp")
@case
def fmt_google_all_version18(s): simple(s,fmt=["--style=Google","--version=18"]); s.w("b.cpp","int  main(){return 0;}\n"); s.g("add","-A"); o=s.run("clang-format","--all-files"); return st(o),s.r("b.cpp")
@case
def fmt_lines_changed_only(s):
    s.w(".clang-format","BasedOnStyle: LLVM\n"); s.cfg(None,["--style=file","--lines-changed-only"]); s.w("a.cpp","int   old;\nint a;\n"); s.w("sp ace.cpp","int   old;\n"); s.base(); s.w("a.cpp","int   old;\nint a;\n\nint   n;\n"); s.w("sp ace.cpp","int   old;\n\nint   n;\n"); s.w("new.cpp","int   n;\n"); s.g("add","-A"); o=s.run(); return st(o),s.r("a.cpp"),s.r("sp ace.cpp"),s.r("new.cpp"),st(s.run("--all-files"))
@case
def fmt_dry_run(s): s.w(".clang-format","BasedOnStyle: LLVM\n"); s.cfg(None,["--style=file","--dry-run"]); s.w("a.cpp","int   a;\n"); s.g("add","-A"); o=s.run(); return st(o),s.r("a.cpp"),"message" if "clang-format-violations" in o else "none"
@case
def fmt_syntax_bad_style(s): s.cfg(None,["--style=nope"]); s.w("a.cpp","int   a;\n"); s.g("add","-A"); o=s.run(); return st(o),re.findall("Invalid.*|.*nope.*",o)[:2]
@case
def noise_no_db_30_files(s):
    s.w(".clang-tidy",NULL); s.cfg(["--extra-arg=-std=c++17"]); s.w("x.txt","x"); s.base()
    for i in range(30): s.w(f"f{i}.cpp",f"int f{i};\n")
    s.w("f7.cpp","int *f7 = 0;\n"); s.g("add","-A"); o=s.run(); return st(o),warns(o),"output lines: %d"%o.count("\n")
@case
def noise_no_compile_commands_30(s):
    s.w(".clang-tidy",NULL); s.cfg(["--no-compile-commands"]); s.w("x.txt","x"); s.base()
    for i in range(30): s.w(f"f{i}.cpp",f"int f{i};\n")
    s.w("f7.cpp","int *f7 = 0;\n"); s.g("add","-A"); o=s.run(); return st(o),warns(o),"output lines: %d"%o.count("\n")
@case
def noise_broken_code_shared_header(s):
    s.w(".clang-tidy",NULL); s.cfg([]); s.w("x.txt","x"); s.db([f"f{i}.cpp" for i in range(12)]); s.base(); s.w("inc/h.h","#pragma once\nint broken( {\n")
    for i in range(12): s.w(f"f{i}.cpp",f'#include "h.h"\nint f{i};\n')
    s.g("add","-A"); o=s.run(); return st(o),len(warns(o)),"output lines: %d"%o.count("\n")

@case
def x_non_ascii(s):
    s.w(".clang-tidy",NULL); s.w(".clang-format","BasedOnStyle: LLVM\n"); s.cfg([],["--style=file"]); s.w("x.txt","x"); s.db(["\u4e2d\u6587 a.cpp"]); s.base()
    s.w("\u4e2d\u6587 a.cpp","int *p = 0; // \u4e2d\u6587 \u00e9 \U0001F600\n"); s.g("add","-A"); o=s.run(); return st(o),"nullptr" in o,"Traceback" in o,"UnicodeEncode" in o
@case
def x_fix_mode(s):
    s.w(".clang-tidy",NULL); s.cfg(["--fix"]); s.w("inc/h.h","#pragma once\n"); s.w("a.cpp",'#include "h.h"\n'); s.db(["a.cpp"],"-I./inc"); s.base()
    s.w("inc/h.h","#pragma once\ninline int *q() { return 0; }\n"); s.w("a.cpp",'#include "h.h"\nint *p = 0;\n'); s.g("add","-A"); o=s.run(); return st(o),s.r("a.cpp"),s.r("inc/h.h"),st(s.run("--all-files"))
@case
def x_parallel_install_fmt(s):
    s.cfg(None,["--style=LLVM","--version=17"])
    for i in range(40): s.w(f"f{i}.cpp","int   a;\n")
    s.g("add","-A"); o=s.run("--all-files"); return st(o),sum(s.r(f"f{i}.cpp")=="int a;\n" for i in range(40)),"Traceback" in o
@case
def x_no_db(s):
    s.cfg([]); s.w("a.cpp","int a;\n"); s.g("add","-A"); o=s.run(); o2=s.run(CI="true"); return st(o),st(o2),"needs a compilation database" in o2
@case
def x_std_headers(s):
    s.w(".clang-tidy","Checks: '-*,modernize-use-nullptr'\n"); s.cfg([]); s.w("x.txt","x"); s.db(["a.cpp"],"-std=c++17"); s.base(); s.w("a.cpp","#include <string>\n#include <vector>\nstd::vector<std::string> v;\nint *p = 0;\n"); s.g("add","-A"); o=s.run(); return st(o),warns(o)
@case
def x_msvc_cmake(s):
    if not shutil.which("cl"): return "no cl"
    s.w(".clang-tidy",NULL); s.cfg([]); s.w("CMakeLists.txt","cmake_minimum_required(VERSION 3.28)\nproject(p CXX)\nset(CMAKE_CXX_STANDARD 20)\nset(CMAKE_EXPORT_COMPILE_COMMANDS ON)\nadd_library(a a.cpp)\ntarget_compile_options(a PRIVATE /W4 /WX /MP /permissive- /Zc:preprocessor)\ntarget_precompile_headers(a PRIVATE <vector>)\n")
    s.w("a.cpp","#include <vector>\nint a(){ std::vector<int> v; return (int)v.size(); }\n"); s.w(".gitignore","build/\n")
    b=subprocess.run("cmake -S . -B build -G Ninja -DCMAKE_CXX_COMPILER=cl",shell=True,cwd=s.d,capture_output=True,encoding="utf-8",errors="replace")
    if b.returncode: return "cmake failed",b.stdout[-300:]+b.stderr[-300:]
    s.base(); s.w("a.cpp",s.r("a.cpp")+"int *p=0;\n"); s.g("add","-A"); o=s.run(); w=warns(o); s.w("a.cpp",s.r("a.cpp").replace("p=0","p=nullptr")); s.g("add","-A"); o2=s.run(); return st(o),w,"clean code:",st(o2),o2[-600:] if "Failed" in o2 else ""
def one(k,v,run):
    s=R(v,run); t=time.time()
    try: x=C[k](s)
    except Exception as e: x=("EXC",repr(e)[:400])
    dt=time.time()-t; shutil.rmtree(s.top,True); return json.loads(json.dumps(x)),dt
if __name__=="__main__":
    Path(TMP+"/gc").write_text("[user]\nname=t\nemail=t@t\n[init]\ndefaultBranch=main\n"); None
    keys=[k for k in C if len(sys.argv)<2 or any(a in k for a in sys.argv[1:])]
    with ThreadPoolExecutor(3) as ex:
      for v in("old","main","new"):
        for r in("pre-commit","prek"): one("fmt_plain",v,r)
      J={(k,r,v):ex.submit(one,k,v,r) for k in keys for r in("pre-commit","prek") for v in("old","main","new")}
    for k in keys:
        for r in("pre-commit","prek"):
            o,m,n=(J[k,r,v].result() for v in("old","main","new"))
            print(f"## {k} [{r}] {o[1]:.1f}/{m[1]:.1f}/{n[1]:.1f}s", "SAME" if o[0]==m[0]==n[0] else "")
            if o[0]==m[0]==n[0]: print("   all:",o[0])
            else:
                print("   v1.11.1:",o[0]); print("   main   :",m[0]); print("   fix    :","= main" if n[0]==m[0] else n[0])
