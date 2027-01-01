"""Local evidence packaging only. A successful process never implies acceptance."""
from datetime import datetime, timezone
import os, json, re, subprocess, sys, unittest, uuid, zipfile
from pathlib import Path
from compose import sha, read, check, catalog, plan
from choose import bounded, select

def now():
    return datetime.now(timezone.utc).isoformat().replace('+00:00','Z')

def instant(t):
    check(re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?Z',t),'time')
    return datetime.fromisoformat(t)

def encode(obj):
    return (json.dumps(obj,sort_keys=True,allow_nan=False)+'\n').encode()

def source_snapshot():
    """Keep only the commit and state. Git errors and filenames stay local."""
    def git(*args):
        return subprocess.check_output(
            ['git', '--no-optional-locks', *args], stderr=subprocess.DEVNULL, timeout=10,
        ).strip()

    try:
        # A standalone unpacking inside another checkout has no source binding.
        git('ls-files', '--error-unmatch', '--', 'SHA256SUMS')
        commit = git('rev-parse', '--verify', 'HEAD').decode('ascii')
        if re.fullmatch('[a-f0-9]{40}([a-f0-9]{24})?', commit):
            dirty = git('status', '--porcelain=v1', '--untracked-files=normal')
            return commit, 'modified' if dirty else 'clean'
    except (OSError, UnicodeError, subprocess.SubprocessError):
        pass
    return None, 'unknown'


def input_digests(args):
    inputs = {'checksums': sha(Path('SHA256SUMS').read_bytes())}
    if '--archive' in args:
        try:
            inputs['archive'] = sha(Path(args[args.index('--archive') + 1]).read_bytes())
        except (IndexError, OSError):
            inputs['archive'] = None
    return inputs


def compose_inputs(mode, args):
    if mode == 'native':
        subprocess.run([sys.executable, '-B', '-m', 'wellmanifest_registry.cli',
                        'check', 'steps.registry.policy'], stdout=sys.stderr, check=True)
        subprocess.run([sys.executable, '-B', 'compose.py', *args], check=True)
    else:
        check(mode == 'replay', 'qualification mode')
        subprocess.run([sys.executable, '-EBs', 'compose.py'], check=True)


def qualify(mode, args):
    """Observe the existing suite directly. Do not infer counts from its exit code."""
    commit, state = source_snapshot()
    inputs = input_digests(args)
    counts = None
    try:
        compose_inputs(mode, args)
        suite = unittest.defaultTestLoader.loadTestsFromNames(['test_flow', 'test_delivery', 'test_atlas'])
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        counts = dict(run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
                      skipped=len(result.skipped), expected_failures=len(result.expectedFailures),
                      unexpected_successes=len(result.unexpectedSuccesses))
        code = 0 if result.wasSuccessful() else 1
        if not result.testsRun and not code:
            code = 5
    except KeyboardInterrupt:
        code = 130
    except subprocess.CalledProcessError as error:
        code = error.returncode if error.returncode > 0 else 128 - error.returncode

    if (commit, state) != source_snapshot() or inputs != input_digests(args):
        state = 'changed'
    if code in (130, 143):
        outcome = 'INTERRUPTED'
    elif code:
        outcome = 'FAILED'
    elif state != 'clean' or not all(inputs.values()):
        outcome = 'UNBOUND'
    elif counts['skipped'] or counts['expected_failures']:
        outcome = 'INCOMPLETE'
    else:
        outcome = 'PASS'
    run = dict(commit=commit, source_state=state, python=sys.version.split()[0],
               inputs_sha256=inputs, counts=counts, outcome=outcome)
    return code, run


def deliver(args,root,mode='select',exit_code=0,*,test_run=None):
    root.mkdir(exist_ok=True,parents=True)
    run=uuid.uuid4().hex
    receipt=dict(schema='cotutorial.local-receipt/v1',run_id=run,started_at=os.environ.get("CF_LOCAL_START",now()),
        version='0.4',native_runtime_executed=False,native_receipt_verified=False,manifest_sha256=sha(Path('adoption.json').read_bytes()),
        mode=mode,production='HOLD',acceptance=False,authority=False,flow_executed=False,
        evidence_boundary='local read-only diagnostic only',source_kind='UNKNOWN',
        correlation=None,event_at=None,observed_at=None,rule=None,selected=False,
        diagnostic_executed=False,diagnostic_exit=None,partial=True,gaps=[])
    if test_run is not None:
        receipt['test_run']=test_run
    result={}
    gap='INVALID_CONTEXT'
    try:
        if mode=='atlas':
            from atlas import qualify
            gap='INCOMPATIBLE_ATLAS_METADATA_OR_PIN'
            result=qualify(args,receipt,root)
            receipt['diagnostic_sha256']=sha(encode(result))
        else:
            if mode!='select':
                if not exit_code:
                    result["generated_sha256"]={p.name:sha(p.read_bytes()) for f in sorted(Path("flows").glob("*.json")) for p in (Path("output")/f.name,Path("output")/(f.stem+".cotutorial.md"))}
                    receipt["source_kind"]="COMPILED_METADATA" if mode in ("native","contract") else "FIXTURE_REPLAY"
                gap='RUNTIME_OR_TEST_FAILURE' if exit_code else 'NO_EVENT_METADATA_ONLY'
                check(False,gap)
            report,rpin,path,pin,corr,rev=args
            gap='REPORT_PIN_OR_FORMAT'
            r=bounded(report,rpin)
            receipt['report_sha256']=rpin
            gap='SUBJECT_MISMATCH'
            check(re.fullmatch('[A-Za-z0-9._-]{1,100}',corr) and re.fullmatch('[a-f0-9]{40}|[a-f0-9]{64}',rev),'context')
            check(r['schema']=='cotutorial.anomaly/v1' and r['correlation']==corr and r['revision']==rev and r['input_sha256']==pin,'subject')
            receipt.update(correlation=corr,revision=rev)
            gap='UNKNOWN_ANOMALY'
            rule=read('rules.json')[r['anomaly']]
            route=read('routes.json')[rule]
            key=route['urn'].split(':')[-1]
            gap='FLOW_PIN_OR_ASSET'
            flow=bounded('flows/'+key+'.json',route['sha256'])
            ops=plan(flow,catalog())
            receipt.update(rule=r['anomaly'],route=rule,flow=route,selected=True,
                artifacts=[dict(urn=n['ref'],revision=n['pin']) for n in flow['nodes']])
            gap='INPUT_CHANGED_OR_MISSING'
            x=bounded(path,pin)
            receipt['input_sha256']=pin
            gap='INPUT_CONTEXT'
            check(x['source'] in ('FIXTURE','EXPLICIT_READBACK') and x['revision']==rev and x['correlation']==corr,'input')
            receipt['source_kind']=x['source']
            gap='MISSING_TIME_OR_DELIVERY'
            event,obs=instant(r['event_at']),instant(r['observed_at'])
            delivery=r['delivery_id']
            check(re.fullmatch('[A-Za-z0-9._-]{1,100}',delivery),'id')
            receipt.update(event_at=r['event_at'],observed_at=r['observed_at'],delivery_id=delivery)
            gap='STALE_OR_FUTURE'
            clock=instant(receipt['started_at'])
            if x['source']=='FIXTURE':
                clock=instant(r['fixture_as_of'])
            check(event<=obs<=clock and (clock-event).total_seconds()<=3600,'age')
            gap='DUPLICATE_DELIVERY'
            marker=root/('seen-'+sha(delivery.encode()))
            with marker.open('x') as f:
                f.write(run)
            gap='MISSING_RUNTIME_OR_DIAGNOSTIC_ERROR'
            answer=select(*args)
            if not answer['executed']:
                gap='EVIDENCE_REQUIRED' if key in ('inventory','tickets') else 'INCOMPATIBLE_DIAGNOSTIC_INPUT'
                check(False,gap)
            raw=answer['result']
            receipt.update(diagnostic_executed=True,diagnostic_exit=0,
                           handler='queue-alerts' if key=='metrics' else 'pr-evidence',
                           diagnostic_sha256=sha(encode(raw)))
            # Never include raw observations, user strings, report text or issue titles.
            result=dict(schema=raw['schema'],production='HOLD',authority=False)
            if key=='metrics':
                result['scheduler']=raw['scheduler']
                result['alerts']=sum(1 for v in x['runs'] if any(v[k] for k in ('hard','held','transient')))
            else:
                result['gap_count']=len(raw['gaps'])
                if raw['gaps']:
                    receipt['gaps'].append('PR_EVIDENCE_INCOMPLETE')
            receipt['gaps'].append('NO_INDEPENDENT_RUNTIME_ACCEPTANCE')
    except FileExistsError:
        receipt['gaps'].append('DUPLICATE_DELIVERY')
    except Exception:
        receipt['gaps'].append(gap)
    payload=encode(result)
    receipt.update(ended_at=now(),output_sha256=sha(payload),
        status='DIAGNOSTIC_ONLY' if receipt['diagnostic_executed'] else 'HOLD',
        exit_code=exit_code if mode not in ('select','atlas') else (0 if receipt['diagnostic_executed'] else 2))
    files={'receipt.json':encode(receipt),'output.json':payload}
    files['SHA256SUMS']=''.join(sha(v)+'  '+k+'\n' for k,v in files.items()).encode()
    dest=root/('return-'+run+'.zip')
    with zipfile.ZipFile(dest,'x',compression=8) as z:
        for k,v in files.items():
            z.writestr(k,v)
    with zipfile.ZipFile(dest) as z:
        check(z.testzip() is None and all(z.read(k)==v for k,v in files.items()),'readback')
    return dict(receipt,return_zip=str(dest),zip_sha256=sha(dest.read_bytes()))

if __name__=='__main__':
    if sys.argv[1]=='qualify':
        mode,args=sys.argv[2],sys.argv[3:]
        code,run=qualify(mode,args)
        if mode=='native' and args[1:2]==['--contract']:
            mode='contract'
        out=deliver([],Path('output/returns'),mode,code,test_run=run)
    else:
        out=deliver(sys.argv[3:],Path('output/returns'),sys.argv[1],int(sys.argv[2]))
    print(json.dumps(out,sort_keys=True))
    sys.exit(out['exit_code'])
