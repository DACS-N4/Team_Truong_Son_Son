import type { Data } from '../../shared/client'
export function Jobs({rows, value, onPick}:{rows:Data['JD'][], value:string, onPick:(s:string)=>void}){
  return <label>Vị trí tuyển dụng
    <select value={value} onChange={e=>onPick(e.target.value)}>
      {rows.map(j=><option key={j.jd_version_id} value={j.jd_version_id}>{j.title}</option>)}
    </select>
  </label>
}
