import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { character } from '../visual/render-frame.mjs';
import timeline from '../SC01_TIMELINE.json';

const W = 1920;
const H = 1080;
const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };
const smooth = (f, a, b) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: (t) => t * t * (3 - 2 * t) });
const drift = (f, span, amount) => interpolate(f, [span[0], span[1]], amount, clamp);
const shots = timeline.subshots;

function shotAt(frame) { return shots.find((s) => frame >= s.start_frame && frame < s.end_frame) ?? shots.at(-1); }
function actor(id, x, y, scale, frame, progress = 0, action = '') {
  return character(id, x, y, scale, frame, 'REST', /knock|gesture|point|open[- ]hand|wave|beckon/i.test(action), progress, action, null, false);
}
function Raw({ markup }) { return <g dangerouslySetInnerHTML={{ __html: markup }} />; }
function Wheel({ frame }) {
  const roll = (frame * 5.8) % 360;
  return <g transform={`translate(${575 + frame * 8} 820)`}>
    <ellipse cy="8" rx="520" ry="76" fill="#111817" opacity=".38" filter="url(#blur)" />
    <path d="M-510-222h962q44 0 69 34l54 87v119h-108q-13-161-159-161T148 18h-323q-14-161-159-161T-493 18h-92v-161Z" fill="url(#towpaint)" stroke="#172021" strokeWidth="12"/>
    <path d="M-450-198h426v199h-473v-145q0-54 47-54Z" fill="#24343a" stroke="#12191a" strokeWidth="10"/>
    <path d="M-433-181h180v150h-236v-100q0-50 56-50Z" fill="url(#glass)"/>
    <path d="M-440-30h420M-485-108h224" stroke="#e6c77e" strokeWidth="8" opacity=".7"/>
    {[-335, 268].map((x) => <g key={x} transform={`translate(${x} 18) rotate(${roll})`}>
      <circle r="146" fill="#171c1e"/><circle r="108" fill="#353c3d"/><circle r="75" fill="#9a9b91"/>
      <circle r="55" fill="#202728"/>{Array.from({length:8},(_,i)=><path key={i} d="M0-98v40" transform={`rotate(${i*45})`} stroke="#bcb9aa" strokeWidth="12"/>)}
      <circle r="18" fill="#d0c8b1"/>
    </g>)}
    <path d="M460-102h129v22H460Z" fill="#f0d49c"/><path d="M-572-28h83" stroke="#bd332d" strokeWidth="18"/>
  </g>;
}
function Sedan({ x, y, scale = 1, frame = 0, gate = false }) {
  return <g transform={`translate(${x} ${y}) scale(${scale})`}>
    <ellipse cy="9" rx="366" ry="34" fill="#111719" opacity=".4" filter="url(#blur)"/>
    <path d="M-344-69q21-57 96-74l97-64q26-18 75-18H85q54 0 95 35l83 38q62 15 92 69l-4 56h-695Z" fill="url(#sedanpaint)" stroke="#263438" strokeWidth="10"/>
    <path d="M-138-184q29-22 64-22h62v68h-229Zm148-22h75q43 4 72 39l45 29H10Z" fill="url(#glass)" stroke="#3c5050" strokeWidth="7"/>
    <path d="M-315-56h610" stroke="#e0d0ad" strokeWidth="6" opacity=".55"/>
    {[-229,218].map((cx)=><g key={cx} transform={`rotate(${frame*4} ${cx} -37)`}><circle cx={cx} cy="-37" r="50" fill="#181e20"/><circle cx={cx} cy="-37" r="27" fill="#aaa99c"/><circle cx={cx} cy="-37" r="9" fill="#485253"/><path d={`M${cx-21}-37h42m-21-21v42`} stroke="#5a6767" strokeWidth="4"/></g>)}
    <path d="M294-104l31 9v24h-30Z" fill="#f4d496"/>
    {gate && <g transform={`translate(${drift(frame,[312,335],[0,-240])} 0)`}><path d="M330-10v-250h22V-10m78 0v-250h22V-10" stroke="#282f2d" strokeWidth="14"/><path d="M330-224h120m-120 48h120m-120 48h120" stroke="#5b635b" strokeWidth="10"/></g>}
  </g>;
}
function House({x, y, scale=1, tone='#b99f7a', flip=false}) {
  return <g transform={`translate(${x} ${y}) scale(${flip?-scale:scale} ${scale})`}>
    <path d="M0 145 270 0l270 145v342H0Z" fill={tone} stroke="#514338" strokeWidth="8"/>
    <path d="M-30 151 270-19l300 170-17 27L270 27 0 179Z" fill="#44392f" stroke="#292a27" strokeWidth="10"/>
    <path d="M54 217h94v115H54zM391 217h94v115h-94z" fill="url(#window)" stroke="#4b4136" strokeWidth="8"/>
    <path d="M101 217v115m337-115v115" stroke="#c5b28c" strokeWidth="5"/>
    <path d="M217 290h105v197H217Z" fill="#554235" stroke="#43362d" strokeWidth="7"/><circle cx="302" cy="389" r="5" fill="#cfb27e"/>
    <path d="M12 351h51v70H12zM473 351h51v70h-51z" fill="#8f785a" opacity=".45"/>
  </g>;
}
function Street({ frame, push = 0 }) {
  const p = push;
  return <>
    <rect width={W} height={H} fill="url(#sky)"/>
    <path d="M0 430 350 260l350 145 360-180 360 190 500-180v304H0Z" fill="#748576" opacity=".8"/>
    <g transform={`translate(${-p*.18} 0)`} opacity=".68"><House x={-200} y={286} scale={.8} tone="#b29a79"/><House x={1510} y={278} scale={.84} tone="#b4a081" flip/></g>
    <g transform={`translate(${-p*.4} 0)`}><House x={-100} y={322} scale={1.13} tone="#c0a783"/><House x={1400} y={302} scale={1.1} tone="#c8b08a" flip/><House x={592} y={365} scale={.78} tone="#d0b995"/></g>
    <path d="M0 467 958 561l962-102v621H0Z" fill="#786d59" opacity=".85"/>
    <path d="M0 659 960 580l960 70v430H0Z" fill="url(#road)"/>
    <path d="M0 659 960 580l960 70" fill="none" stroke="#d2bd95" strokeWidth="8" opacity=".48"/>
    <path d="M0 792 960 674l960 102M0 978 960 824l960 136" fill="none" stroke="#e0cc9f" strokeWidth="4" opacity=".22"/>
    <g opacity=".3"><path d="M0 620 960 562m-960 94 960-78M1920 610l-960-48m960 114-960-78" stroke="#302f2a" strokeWidth="8"/></g>
    <g transform={`translate(${-p*.72} 0)`} opacity=".76"><path d="M0 590q480-48 980 0t940-16" fill="none" stroke="#3d4039" strokeWidth="22"/><path d="M0 653q480-48 980 0t940-16" fill="none" stroke="#3d4039" strokeWidth="22"/>{Array.from({length:16},(_,i)=><path key={i} d={`M${i*135-10} 562v116`} stroke="#393d36" strokeWidth="13"/> )}</g>
    <g transform={`translate(${1520+Math.sin(frame/40)*4} 614)`}><path d="M0 0q-6-124 10-264m0 133-95-115m97 67 104-123" stroke="#514538" strokeWidth="26" fill="none"/><circle cx="-42" cy="-245" r="103" fill="#4e6c50"/><circle cx="55" cy="-269" r="100" fill="#5b7653"/><circle cx="125" cy="-213" r="95" fill="#71815a"/></g>
  </>;
}
function Foreground({frame}) { return <g opacity=".82"><path d="M0 947q360-32 700 10m448-17q410 61 772-8" stroke="#171d1d" strokeWidth="8" opacity=".5"/><path d="M-20 1056h1960" stroke="#101719" strokeWidth="54" opacity=".22"/><g opacity=".3">{Array.from({length:58},(_,i)=><ellipse key={i} cx={(i*173+frame*2)%1920} cy={718+(i*47)%338} rx={14+(i%4)*7} ry="2" fill="#d8c49a"/> )}</g></g> }
function DamarCar({frame}) { return <><Sedan x={1090 + drift(frame,[240,312],[100,-28])} y={785} scale={1.28} frame={frame}/><g opacity=".42" transform={`translate(${1090 + drift(frame,[240,312],[100,-28])} 790)`}><ellipse rx="420" ry="112" fill="#e4c581" filter="url(#glow)"/></g></> }
function Ledger({frame}) { const tilt=drift(frame,[360,431],[8,-2]); return <g transform={`translate(960 794) rotate(${tilt})`}><path d="M-308-203q148-28 300 14v390q-149-32-300 2Z" fill="#eadfc8" stroke="#574a3d" strokeWidth="10"/><path d="M-8-189q144-44 316-8v388q-161-24-316 18Z" fill="#e2d4b7" stroke="#574a3d" strokeWidth="10"/><path d="M-282-135h233m-233 38h233m-233 38h233m-233 38h233m80-112h235m-235 38h235m-235 38h235m-235 38h235" stroke="#91826a" strokeWidth="6" opacity=".75"/><g transform={`translate(${drift(frame,[360,431],[330,90])} 79)`}><path d="M-82-22h162v67H-82z" fill="#c5ad79" stroke="#645238" strokeWidth="5"/><path d="M-40 10h80" stroke="#4a584e" strokeWidth="6"/></g></g> }
function KnockDoor() { return <g><path d="M700 738V318q0-58 58-58h404q58 0 58 58v420Z" fill="#4c3a2f" stroke="#2c2925" strokeWidth="18"/><path d="M743 725V332q0-34 35-34h366q34 0 34 34v393Z" fill="#70543e"/><path d="M930 303v423m237-423v423" stroke="#503b2b" strokeWidth="7"/><circle cx="1135" cy="518" r="10" fill="#d6b87b"/><path d="M590 738h825" stroke="#332b25" strokeWidth="24"/></g> }
function Coffee() { return <g transform="translate(960 600)"><ellipse cy="266" rx="370" ry="38" fill="#111615" opacity=".35"/><path d="M-258 99h516l-34 195q-221 45-448 0Z" fill="#eee3c8" stroke="#695c4a" strokeWidth="13"/><path d="M-221 117h442l-28 146q-190 31-386 0Z" fill="#442b1d"/><path d="M258 130q113-12 115 79-2 79-131 71" fill="none" stroke="#eee3c8" strokeWidth="27"/><path d="M-163 79q-41-91 31-132m96 127q-30-108 46-153m62 151q-7-81 41-117" fill="none" stroke="#fff5d6" strokeWidth="12" opacity=".42"/><path d="M-630 315q650-65 1260 0" stroke="#604632" strokeWidth="34"/></g> }

export const Scene01Remotion = () => {
  const frame = useCurrentFrame();
  const shot = shotAt(frame);
  const local = frame - shot.start_frame;
  const dur = shot.end_frame - shot.start_frame;
  const progress = local / Math.max(1, dur - 1);
  const push = shot.visual_2d.camera === 'push' ? progress * 42 : shot.visual_2d.camera === 'track' ? Math.sin(progress*Math.PI)*68 : 0;
  const move = shot.id === 'SH001.01' ? <Wheel frame={frame}/> : null;
  const opening = shot.start_frame < 240 && frame >= 48;
  let actors = null;
  if (shot.start_frame === 48 || (shot.start_frame >= 624 && shot.start_frame < 936)) {
    const ids = shot.visual_2d.cast_override;
    const lanes = [430, 790, 1370, 1660];
    actors = <Raw markup={ids.map((id,i)=>actor(id,lanes[i%lanes.length]+(i%2?1:-1)*(1-smooth(frame,shot.start_frame+i*26,shot.start_frame+i*26+92))*116+Math.sin(frame/27+i)*8, 1022-i*34, .68+i*.055, frame, progress, i===0?'walk out from the doorway and look down the alley':i===1?'turn and take two steps toward the street':'walk slowly toward the gate')).join('')} />;
  }
  if (shot.start_frame===240) actors=<><DamarCar frame={frame}/><Raw markup={actor('DAMAR',1550,1000,.89,frame,progress,'confident, relaxed posture')}/></>;
  if (shot.start_frame===312) actors=<><DamarCar frame={frame}/><Raw markup={actor('DAMAR',1515,1000,.85,frame,progress,'waits beside the automatic gate')}/></>;
  if (shot.start_frame===336) actors=<g transform={`translate(1050 510) rotate(${Math.sin(frame/12)*3})`}><path d="M-300-20q65-230 300-250 235 20 300 250Z" fill="#557286"/><path d="M-330 0h660" stroke="#3c4c4e" strokeWidth="24"/><rect x="148" y="-160" width="63" height="40" rx="7" fill="#c5a263" stroke="#443d32" strokeWidth="8"/><circle cx="180" cy="-140" r="14" fill="#e4d4a8"/></g>;
  if (shot.start_frame===360) actors=<Ledger frame={frame}/>;
  if (shot.start_frame===432) actors=<><KnockDoor/><Raw markup={actor('RT',835,1005,.84,frame,progress,'knocks at door')+actor('RIAN',1270+smooth(frame,448,493)*24,1005,.9,frame,progress,'freezes, looks away and avoids eye contact')}/></>;
  if (shot.start_frame===504) actors=<Raw markup={actor('RT',845,1005,.92,frame,progress,'watch Rian')+actor('RIAN',1265,1005,.96,frame,progress,'awkward glance toward alley')}/>;
  if (shot.start_frame===552) actors=<Raw markup={actor('RIAN',1040,1010,1.16,frame,progress,'self-aware small smile')}/>;
  if (shot.start_frame===936) actors=<Raw markup={actor('JOKO',1040,1028,1.32,frame,progress,'curious raised brows')}/>;
  if (shot.start_frame===1032) actors=<Coffee/>;
  const truckTiny = opening ? <g transform={`translate(${1080-drift(frame,[48,240],[0,330])} 600) scale(${.22+smooth(frame,48,240)*.22})`}><path d="M0 0h370v150H0z" fill="#52645e"/><path d="M230-90h140v240H230z" fill="#657a72"/><circle cx="90" cy="150" r="43" fill="#1a2021"/><circle cx="288" cy="150" r="43" fill="#1a2021"/></g> : null;
  const isDoor=shot.start_frame===432;
  const arrivingTruck = (shot.start_frame >= 624 && shot.start_frame < 936) ? <g transform={`translate(${1080-drift(frame,[624,930],[250,0])} 565) scale(${.28+smooth(frame,624,930)*.1})`}><path d="M0 0h370v150H0z" fill="#8c3b2e" stroke="#352a25" strokeWidth="12"/><path d="M230-90h140v240H230z" fill="#9e4734" stroke="#352a25" strokeWidth="12"/><path d="M248-70h110v90H248z" fill="url(#glass)"/><circle cx="92" cy="150" r="43" fill="#1a2021"/><circle cx="290" cy="150" r="43" fill="#1a2021"/></g> : null;
  return <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="sky" x2="0" y2="1"><stop stopColor="#829c9b"/><stop offset=".58" stopColor="#d1bea0"/><stop offset="1" stopColor="#e7c99b"/></linearGradient>
      <linearGradient id="road" x2="0" y2="1"><stop stopColor="#727269"/><stop offset="1" stopColor="#343d3c"/></linearGradient>
      <linearGradient id="towpaint" x2="0" y2="1"><stop stopColor="#b64a34"/><stop offset=".45" stopColor="#853629"/><stop offset="1" stopColor="#4a2925"/></linearGradient>
      <linearGradient id="sedanpaint" x2="0" y2="1"><stop stopColor="#91a59e"/><stop offset=".4" stopColor="#526a67"/><stop offset="1" stopColor="#293c3d"/></linearGradient>
      <linearGradient id="glass" x2=".2" y2="1"><stop stopColor="#d6e0d8"/><stop offset=".35" stopColor="#7e9b9a"/><stop offset="1" stopColor="#30494d"/></linearGradient>
      <linearGradient id="window" x2="0" y2="1"><stop stopColor="#c9d4c7"/><stop offset=".4" stopColor="#718a85"/><stop offset="1" stopColor="#31494a"/></linearGradient>
      <radialGradient id="glow"><stop stopColor="#f6d69a" stopOpacity=".4"/><stop offset="1" stopColor="#f6d69a" stopOpacity="0"/></radialGradient>
      <filter id="blur"><feGaussianBlur stdDeviation="16"/></filter>
      <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".78" numOctaves="2" seed="8"/><feColorMatrix values=".35 0 0 0 .3 .35 0 0 0 .27 .35 0 0 0 .22 0 0 0 .13 0"/></filter>
      <radialGradient id="vignette"><stop offset=".5" stopColor="#11191c" stopOpacity="0"/><stop offset="1" stopColor="#11191c" stopOpacity=".46"/></radialGradient>
    </defs>
    <g transform={`translate(${push*.15} 0) scale(${1+push*.00032})`}><Street frame={frame} push={push}/></g>
    {move}{truckTiny}{arrivingTruck}
    {isDoor ? <rect width={W} height={H} fill="#bdab8d"/> : null}
    {shot.start_frame===1032 ? <g><rect width={W} height={H} fill="#37291e"/><path d="M0 0h1920v655H0Z" fill="#8a6040"/><path d="M0 0h1920v490H0Z" fill="#533b2b"/><path d="M0 465h1920v75H0Z" fill="#d0a66e"/><path d="M0 775q480-84 960-8t960-4v317H0Z" fill="#4a3627"/><g opacity=".35"><path d="M100 0v480m235-480v480m245-480v480m262-480v480m270-480v480m252-480v480" stroke="#c08c57" strokeWidth="9"/><path d="M0 180h1920M0 345h1920" stroke="#d2a675" strokeWidth="7"/></g><path d="M1500 0h420v465h-420Z" fill="#182b2d" opacity=".65"/><path d="M1700 0v465m-200-225h420" stroke="#bd9e71" strokeWidth="12"/><ellipse cx="340" cy="284" rx="220" ry="156" fill="#efc77e" opacity=".08"/></g> : null}
    {actors}
    {shot.start_frame===48 || (shot.start_frame>=624&&shot.start_frame<936) ? <Foreground frame={frame}/> : null}
    <rect width={W} height={H} fill="url(#vignette)" pointerEvents="none"/>
    <rect width={W} height={H} filter="url(#grain)" opacity=".2" pointerEvents="none"/>
    <rect width={W} height={H} fill="#e2b976" opacity={interpolate(frame,[0,1080],[.07,.02],clamp)} pointerEvents="none"/>
    {shot.start_frame===1032 ? <rect width={W} height={H} fill="#211a14" opacity={interpolate(frame,[1032,1079],[0,.12],clamp)} pointerEvents="none"/> : null}
  </svg>;
};
