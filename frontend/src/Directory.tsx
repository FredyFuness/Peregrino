import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Church, MapPin, Search } from 'lucide-react';

type Service = {
  kind: 'misa' | 'confesion' | 'adoracion' | 'capilla' | 'apertura';
  description: string; source_url: string; verified_at: string;
  published_at?: string; days?: string; times?: string[];
  week_of_month?: number; valid_from?: string; valid_until?: string; corroborating_url?: string;
};
type Parish = {
  id: number; name: string; city: string; municipality?: string; department: string;
  address?: string; phone?: string; source_url?: string; diocese?: string;
  website?: string; maps_url?: string; latitude?: number; longitude?: number;
  verified_at?: string; social_urls?: string[]; services: Service[];
};
const labels = { misa: 'Misa', confesion: 'Confesión', adoracion: 'Adoración', capilla: 'Capilla del Santísimo', apertura: 'Apertura' };
const days = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado'];
const normalize = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const localDay = new Intl.DateTimeFormat('sv-SE', {timeZone:'America/El_Salvador', year:'numeric', month:'2-digit', day:'2-digit'});
const localWeekday = new Intl.DateTimeFormat('es-SV', {timeZone:'America/El_Salvador', weekday:'long'});

async function getRows(url: string, signal: AbortSignal): Promise<Parish[]> {
  const response = await fetch(url, {signal});
  if (!response.ok) throw new Error('No se pudo descargar el directorio');
  const rows: Parish[] = await response.json();
  if (!Array.isArray(rows) || !rows.length || rows.some(p => !p.name || !Array.isArray(p.services))) {
    throw new Error('Versión del directorio incompatible');
  }
  return rows;
}

async function load(signal: AbortSignal) {
  const api = import.meta.env.VITE_API_URL?.replace(/\/$/, '');
  if (api) {
    const remote = new AbortController();
    const abort = () => remote.abort();
    signal.addEventListener('abort', abort, {once:true});
    const timeout = window.setTimeout(abort, 3500);
    try { return await getRows(api + '/api/v1/churches', remote.signal); }
    catch (error) { if (signal.aborted) throw error; }
    finally { clearTimeout(timeout); signal.removeEventListener('abort', abort); }
  }
  return getRows(import.meta.env.BASE_URL + 'churches.json', signal);
}

function safeUrl(value?: string) {
  if (!value) return undefined;
  try { return new URL(value).protocol === 'https:' ? value : undefined; } catch { return undefined; }
}
function ParishCard({p, services}: {p: Parish; services: Service[]}) {
  const coords = Number.isFinite(p.latitude) && Number.isFinite(p.longitude);
  const query = coords ? [p.latitude,p.longitude].join(',') : [p.name,p.address,p.city,p.department,'El Salvador'].filter(Boolean).join(', ');
  const map = safeUrl(p.maps_url) || 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(query);
  const phone = p.phone?.replace(/\D/g, '');
  const share = [p.name, p.city + ', ' + p.department, ...services.map(s => labels[s.kind] + ' · ' + s.description + ' ' + s.source_url), map].join('\n');
  return <article className="result">
    <div className="parish-visual" aria-hidden="true"><Church size={48}/><span>Imagen no disponible</span></div>
    <div><h2>{p.name}</h2><p>{[p.city,p.municipality,p.department].filter(Boolean).join(' · ')}</p>
      {p.diocese && <p>{p.diocese}</p>}{p.address && <p>{p.address}</p>}
      {(['misa','confesion','adoracion','capilla','apertura'] as const).map(kind => {
        const entries = services.filter(s => s.kind === kind);
        if (!entries.length) return ['misa','confesion'].includes(kind) ? <p key={kind}>{labels[kind]} · Horario pendiente de confirmar</p> : null;
        return <details key={kind} open={kind === 'misa'}><summary>{kind === 'misa' ? 'Horarios de misa' : labels[kind] + ' · Ver información'}</summary>
          {entries.map((s,index) => <p key={index}>{s.description}<br/>
            {s.valid_from || s.valid_until ? 'Temporal · ' + [s.valid_from,s.valid_until].filter(Boolean).join(' – ') + ' · ' : ''}
            <small>Verificado el {s.verified_at}{s.published_at && ' · Publicado el ' + s.published_at} · <a href={safeUrl(s.source_url)} target="_blank" rel="noreferrer">Fuente</a>{safeUrl(s.corroborating_url) && <> · <a href={s.corroborating_url} target="_blank" rel="noreferrer">Corroboración</a></>}</small></p>)}</details>;
      })}
      {phone && <p><a href={'tel:+'+(phone.length===8?'503':'')+phone}>{p.phone}</a></p>}
      <a className="map-action" href={map} target="_blank" rel="noreferrer"><MapPin size={18}/>{coords||p.maps_url?'Abrir en Google Maps':'Buscar en Google Maps'}</a>
      <a className="map-action" href={'https://wa.me/?text='+encodeURIComponent(share)} target="_blank" rel="noreferrer">Compartir por WhatsApp</a>
      {safeUrl(p.source_url) && <p><a href={p.source_url} target="_blank" rel="noreferrer">Fuente del templo</a>{p.verified_at && ' · '+p.verified_at}</p>}
      {safeUrl(p.website) && <p><a href={p.website} target="_blank" rel="noreferrer">Sitio oficial</a></p>}
      {Array.isArray(p.social_urls) && p.social_urls.filter(x=>safeUrl(x)).map(url=><p key={url}><a href={url} target="_blank" rel="noreferrer">Red social oficial</a></p>)}
    </div>
  </article>;
}

export default function Directory() {
  const [params, setParams] = useSearchParams();
  const [rows, setRows] = useState<Parish[]>([]);
  const [error, setError] = useState(false);
  const [limit, setLimit] = useState(20);
  const [date,setDate] = useState(()=>localDay.format(new Date()));
  useEffect(() => {
    const controller = new AbortController();
    load(controller.signal).then(data=>{if (!controller.signal.aborted) setRows(data);})
      .catch(()=>{if (!controller.signal.aborted) setError(true);});
    const timer = window.setInterval(()=>setDate(localDay.format(new Date())),30000);
    return ()=>{ controller.abort(); clearInterval(timer); };
  }, []);
  const value = (k:string)=>params.get(k)||'';
  const update = (changes: Record<string,string>) => {
    const next = new URLSearchParams(window.location.search);
    if (!('hoy' in changes) && ('dia' in changes || 'tipo' in changes)) next.delete('hoy');
    for (const [k,v] of Object.entries(changes)) { if (v) next.set(k,v); else next.delete(k); }
    setParams(next,{replace:true}); setLimit(20);
  };
  const department=value('departamento'), district=value('distrito'), kind=value('tipo'), day=value('dia'), after=value('desde');
  const todayOnly = value('hoy') === '1';
  const effectiveDay = todayOnly ? localWeekday.format(new Date()) : day;
  const options = (values:string[])=>[...new Set(values)].sort((a,b)=>a.localeCompare(b,'es')).map(v=><option key={v}>{v}</option>);
  const filtered = rows.map(p=>({p,services:p.services.filter(s=>(!s.valid_until||s.valid_until>=date))}))
    .filter(({p,services})=>{
      if ((department && department!==p.department)||(district && district!==p.city)) return false;
      if (!normalize([p.name,p.city,p.municipality,p.department,p.address].join(' ')).includes(normalize(value('q').trim()))) return false;
      if (!kind && !effectiveDay && !after) return true;
      return services.some(s=>(!kind || kind===s.kind) && (!effectiveDay || normalize(s.days||'')===normalize(effectiveDay)) && (!todayOnly || ((!s.valid_from || s.valid_from<=date) && (!s.week_of_month || Math.ceil(Number(date.slice(-2))/7)===s.week_of_month))) && (!after || s.times?.some(t=>t>=after)));
    })
    .sort((a, b) => Number(b.services.some(s => s.kind === 'misa')) - Number(a.services.some(s => s.kind === 'misa')));
  return <section className="section directory"><span className="eyebrow">DIRECTORIO</span><h1>Encuentra tu iglesia</h1>
    <form className="searchbar" onSubmit={e=>e.preventDefault()}><Search size={19}/><input aria-label="Buscar en el directorio" placeholder="Nombre, municipio o departamento" value={value('q')} onChange={e=>update({q:e.target.value})} maxLength={120}/><button>Buscar</button></form>
    <div className="directory-filters">
      <label>Departamento<select aria-label="Departamento" value={department} onChange={e=>update({departamento:e.target.value,distrito:''})}><option value="">Todos</option>{options(rows.map(p=>p.department))}</select></label>
      <label>Distrito<select aria-label="Distrito" value={district} onChange={e=>update({distrito:e.target.value})}><option value="">Todos</option>{options(rows.filter(p=>!department||p.department===department).map(p=>p.city))}</select></label>
      <label>Servicio<select aria-label="Servicio" value={kind} onChange={e=>update({tipo:e.target.value,dia:'',desde:''})}><option value="">Todos</option>{(['misa','confesion','adoracion'] as const).map(k=><option key={k} value={k}>{labels[k]}</option>)}</select></label>
      <label>Día de misa<select aria-label="Día de misa" value={effectiveDay} onChange={e=>update({dia:e.target.value,tipo:'misa'})}><option value="">Cualquier día</option>{options(days)}</select></label>
      <label>Misas desde las<input type="time" value={after} onChange={e=>update({desde:e.target.value,tipo:'misa'})}/></label>
      <button onClick={()=>update({tipo:'misa',dia:localWeekday.format(new Date()),desde:'',hoy:'1'})}>Misas de hoy</button>
      <button onClick={()=>{setParams({});setLimit(20);}}>Limpiar filtros</button>
    </div>
    {error?<p role="alert">No pudimos cargar el directorio. Inténtalo más tarde.</p>:!rows.length?<p role="status">Cargando iglesias…</p>:<>
      <p role="status">{filtered.length?filtered.length+' templos encontrados':'No hay templos que coincidan con estos filtros.'}</p>
      <div className="results">{filtered.slice(0,limit).map(({p,services})=><ParishCard key={p.id} p={p} services={services}/>)}</div>
      {filtered.length>limit && <button onClick={()=>setLimit(limit+20)}>Ver más templos</button>}
    </>}
    <p className="notice">Los horarios pueden cambiar. Confirma con la parroquia antes de viajar.</p>
  </section>;
}
