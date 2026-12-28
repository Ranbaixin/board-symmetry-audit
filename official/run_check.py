# Copyright 2026 Ran Baixin. SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Rebuild checks on the OpenML estimator, features and serialized predictions."""
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter
import io,csv,re,json,hashlib
import numpy as np
T={'board':(49,50,958,'predictive_accuracy','openml/49')}
ID={k:v[:4] for k,v in T.items()}
K={'board':["occupancy","marks","marks_regions","regions","orbit"]}
SEEDS={'board':4901}
ARMS={"occupancy":[0,1,2,3,4,5,6,7,8],"marks":[0,1,2,3,4,5,6,7,8],"marks_regions":[0,1,2,3,4,5,6,7,8],"regions":[0,1,2,3,4,5,6,7,8],"orbit":[0,1,2,3,4,5,6,7,8]}
CREDIT=''
PIN='12325f865d6cf4f036e17c812d1edde6b2dfaec9d2d45e5cbf7cf6f4afcbd482'
CLASSES={'board':['negative','positive']}
CREDITS={'board':"D. Aha, Tic-Tac-Toe Endgame, UCI 101, 10.24432/C5688J, CC BY 4.0. All nine board positions. Compare empirical lookups by occupancy, mark count, regional counts and full symmetry orbits. Terminal boards only. Rotated or reflected copies can occur in training. This score does not measure transfer to new symmetry classes."}
def tagname(tag,key):return 'terminal_symmetry_'+key.lower()
def details(tag,key):return 'Retrospective.'+tag+'.'+key+'.Official_folds.Codex_GPT-6'
def array(tag,rows):
    if tag=='rain':return np.asarray(rows,dtype=float)
    c=CLASSES[tag]
    return np.array([[*r[:4],c.index(r[4]),c.index(r[5]),*r[6:]] for r in rows],dtype=float)
def arff(tag,raw):
    h,b=re.split(rb'(?im)^@data[ \t]*\r?\n',raw,maxsplit=1)
    assert ('@RELATION openml_task_'+str(T[tag][0])+'_predictions').encode() in h
    attr=[v.decode().split(None,2) for v in h.splitlines() if v.upper().startswith(b'@ATTRIBUTE')]
    columns=[v[1] for v in attr]
    if tag=='rain':
        assert columns==['repeat','fold','row_id','prediction','truth']
    else:
        c=CLASSES[tag]
        assert columns==['repeat','fold','sample','row_id','prediction','correct']+['confidence.'+s for s in c]
        assert all(a[-1].strip('{}').split(', ')==c for a in attr[4:6])
    a=array(tag,list(csv.reader(io.StringIO(b.decode().strip()))))
    n=T[tag][2]
    assert a.shape==(n,5 if tag=='rain' else 8) and np.isfinite(a).all() and not a[:,0].any()
    if tag!='rain':
        assert not a[:,2].any() and set(a[:,5])=={0,1}
        assert ((a[:,6:]>=0)&(a[:,6:]<=1)).all()
        np.testing.assert_allclose(a[:,6:].sum(1),1,atol=1e-13,rtol=0)
        np.testing.assert_array_equal(a[:,6:].argmax(1),a[:,4])
    np.testing.assert_array_equal(np.sort(a[:,2 if tag=='rain' else 3]),np.arange(n))
    assert set(a[:,1])==set(range(10)) and np.all(np.diff(a[:,1])>=0)
    return a
def metrics(tag,a):
    if tag=='rain':
        v=a[:,3]-a[:,4]
        return dict(n=len(a),mae=float(np.mean(np.abs(v))),rmse=float(np.sqrt(np.mean(v*v))))
    return dict(n=len(a),correct=int((a[:,4]==a[:,5]).sum()),accuracy=float(np.mean(a[:,4]==a[:,5])),brier=float(np.square(a[:,7]-a[:,5]).mean()))
def file_sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def config(tag,key,items,fullname,flow_default=False):
    assert tag in K and key in K[tag]
    ref=Path(__file__).resolve().parent/'parameters.json'
    assert file_sha(ref)==PIN
    frozen=json.loads(ref.read_text())[key]
    assert re.fullmatch(re.escape(frozen['name'])+r'(?:\([1-9][0-9]*\))?',fullname)
    def compare(pairs,expand=False):
        out=[]
        for name,val in pairs:
            if expand and name=='transformers':
                for arg in val:
                    if arg.get('oml-python:serialized_object')=='composition_step_constant':
                        assert arg['value']['key'] in ('wind','center')
                        arg['oml-python:serialized_object']='component_reference'
            if name=='encoded_missing_value' and not isinstance(val,dict):
                assert isinstance(val,float) and np.isnan(val)
                val={'encoded':'NaN'}
            out.append((name,json.dumps(val,sort_keys=True,allow_nan=False)))
        return Counter(out)
    expected=compare(frozen['settings'],not flow_default)
    assert all(isinstance(v,str) and len(v)<2000 for _,v in items)
    actual=compare((u,json.loads(v)) for u,v in items)
    assert actual==expected,(actual-expected,expected-actual)
    return [ARMS[key]]
def check_doc(tag,key,xml,fullname=None):
    doc=ET.fromstring(xml)
    assert doc.findtext('{*}task_id')==str(T[tag][0])
    assert doc.findtext('{*}run_details')==details(tag,key)
    text=doc.findtext('{*}setup_string')
    assert all(v in text for v in [CREDITS[tag],'Configuration '+key+'. Official ten folds.','OpenAI Codex (GPT-6)'])
    assert tagname(tag,key) in [v.text for v in doc.findall('{*}tag')]
    if fullname:return config(tag,key,[(q.findtext('{*}name'),q.findtext('{*}value')) for q in doc.findall('{*}parameter_setting')],fullname)
