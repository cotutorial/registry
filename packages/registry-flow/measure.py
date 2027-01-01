"""Linux operator measurement. Collect only bounded, non-identifying facts."""
import json, os, platform, resource, shutil, statistics, subprocess, time
from pathlib import Path

def tool(name):
    if not shutil.which(name):
        return 'NOT_FOUND'
    return subprocess.run([name,'--version'],text=True,capture_output=True,timeout=5).stdout.splitlines()[0]

def limit(name):
    p=Path('/sys/fs/cgroup')/name
    return p.read_text().strip() if p.is_file() else 'UNKNOWN'

def benchmark():
    times=[]
    for _ in range(5):
        t=time.monotonic()
        subprocess.run(['bash','start.sh'],check=True,capture_output=True,timeout=15)
        times.append(round(time.monotonic()-t,4))
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    return dict(os=platform.freedesktop_os_release()['PRETTY_NAME'],kernel=platform.release(),
        arch=platform.machine(),python=platform.python_version(),cpu_affinity_count=len(os.sched_getaffinity(0)),
        cpu_max=limit('cpu.max'),memory_max=limit('memory.max'),tools={x:tool(x) for x in
        ['bash','sha256sum','git','cargo','rustc','docker']},wall_seconds=times,
        median_seconds=statistics.median(times),max_child_rss_kib=usage.ru_maxrss,
        total_child_cpu_seconds=round(usage.ru_utime+usage.ru_stime,4),
        output_bytes=sum(p.stat().st_size for p in Path('output').glob('*') if p.is_file()),
        projected_bytes=sum(p.stat().st_size for p in Path('library').glob('*/*') if p.is_file()))

if __name__=='__main__':
    print(json.dumps(benchmark(),indent=2))
