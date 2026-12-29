import type { Data } from '../../shared/client'
export function Profiles({rows, value, onPick}:{rows:Data['CV'][], value:string, onPick:(s:string)=>void}){
  return <label>Hồ sơ ứng viên
    <select value={value} onChange={e=>onPick(e.target.value)}>
      {rows.map(c=><option key={c.cv_version_id} value={c.cv_version_id}>{c.label}</option>)}
    </select>
  </label>
}
