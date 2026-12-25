"""Convert a standalone IDEALIS HTML file to the desktop renderer. Fails rather than silently mismatching a changed interface."""
from pathlib import Path
import re, sys
root=Path(__file__).resolve().parents[1]
if len(sys.argv)!=2:
    raise SystemExit("Usage: python3 scripts/import_html.py /path/to/mechanics_simulator-5.html")
source=Path(sys.argv[1])
s=source.read_text(encoding="utf-8")
def rep(a,b):
    global s
    if s.count(a)!=1:
        raise ValueError(f"Missing or ambiguous integration point: {a[:100]}. Update the desktop integration script before building.")
    s=s.replace(a,b)
if "window.idealisDesktop?.onFileAction" not in s:
    rep("$('#bLoad').onclick=()=>{if(!fileDialogsOpen()&&!tlBusy)$('#fLoad').click();};",'''async function openNativeExperiment(){
      if(fileDialogsOpen()||tlBusy||nativeOpening)return;
      if(!window.idealisDesktop){$('#fLoad').click();return;}
      nativeOpening=true;
      try{const text=await window.idealisDesktop.openExperiment();if(typeof text==='string')loadExperimentText(text);}catch(err){toast('파일을 읽을 수 없어요');}finally{nativeOpening=false;}
    }
    let nativeOpening=false;
    $('#bLoad').onclick=openNativeExperiment;''')
    rep("  let data;try{data=JSON.parse(await f.text());", "  try{loadExperimentText(await f.text());}catch(err){toast('파일을 읽을 수 없어요');}\n};\nfunction loadExperimentText(text){\n  let data;try{data=JSON.parse(text);")
    rep("    const prevScene=scene,prevSim=sim,prevTimeline=timeline,prevSel=sel;\n    try{scene=Object.assign(newScene(),data);const removed=migrateScene();sel=null;setRunning(false);buildSim();renderProps();applyGlobalsToUI();", "    const prevScene=scene,prevSim=sim,prevTimeline=timeline,prevSel=sel,prevCam={...cam};\n    try{const frame=data._idealisFrame;delete data._idealisFrame;scene=Object.assign(newScene(),data);const removed=migrateScene();sel=null;setRunning(false);buildSim();setTool('select');if(frame&&[frame.x,frame.y,frame.w,frame.h].every(Number.isFinite)&&frame.w>0&&frame.h>0){cam.x=frame.x;cam.y=frame.y;cam.S=clamp(Math.min(cw/frame.w,ch/frame.h),8,400);const f=frame.selection;if(f&&typeof f.kind==='string'&&Number.isInteger(f.id)&&objOf(f))sel={kind:f.kind,id:f.id};}renderProps();applyGlobalsToUI();")
    rep("timeline=prevTimeline;sel=prevSel;renderProps();", "timeline=prevTimeline;sel=prevSel;Object.assign(cam,prevCam);renderProps();")
    rep("  });\n};\n\n// ================= 실험 기록 · 조건 검색", "  });\n}\nif(window.idealisDesktop?.onFileAction){\n  $('#fileMenuWrap').hidden=true;\n  const actions={new:()=>$('#bNew').click(),save:()=>$('#bSave').click(),open:openNativeExperiment,png:()=>exportImage('png',view.grid),svg:()=>exportImage('svg',view.grid)};\n  window.idealisDesktop.onFileAction(action=>{if(fileDialogsOpen()||tlBusy||nativeOpening||$('#tlDialog').style.display==='flex')return;if(Object.hasOwn(actions,action))actions[action]();});\n}\n\n// ================= 실험 기록 · 조건 검색")
    rep("else if(k==='s'){e.preventDefault();$('#bSave').click();}","else if(k==='s'){if(!window.idealisDesktop){e.preventDefault();$('#bSave').click();}}")
    rep("else if(k==='o'){e.preventDefault();$('#bLoad').click();}","else if(k==='o'){if(!window.idealisDesktop){e.preventDefault();$('#bLoad').click();}}")
    rep("else if(k==='e'){e.preventDefault();exportImage(e.shiftKey?'svg':'png',view.grid);}","else if(k==='e'){if(!window.idealisDesktop){e.preventDefault();exportImage(e.shiftKey?'svg':'png',view.grid);}}")

    # Remove the browser-only preset catalog. The examples are separate JSON.
    if 'id="sPreset"' in s:
        s,n=re.subn(r'  <select id="sPreset"[^>]*>.*?</select>\n','',s,flags=re.S)
        if n!=1:raise ValueError("Preset dropdown changed")
        a=s.index('// ================= 예제 =================')
        b=s.index('// ================= 헤더 =================',a)
        s=s[:a]+s[b:]
        s,n=re.subn(r"^\$\('#sPreset'\)\.onchange=.*\n",'',s,flags=re.M)
        if n!=1:raise ValueError("Preset event changed")
        rep("scene=newScene();resize();loadPreset('slope');setTool('select');","scene=newScene();resize();buildSim();renderProps();applyGlobalsToUI();setTool('select');")
if not all(x in s for x in ('window.idealisDesktop?.onFileAction','openNativeExperiment','function loadExperimentText(')):
    raise ValueError("Desktop bridge is absent")
if any(x in s for x in ('sPreset','PRESETS','loadPreset','USER_PRESET_DATA')):
    raise ValueError("Built-in example catalog still exists; check the updated HTML")
(root/'index.html').write_text(s,encoding='utf-8')
print("Updated index.html (desktop renderer)")
