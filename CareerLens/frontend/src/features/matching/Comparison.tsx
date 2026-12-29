import {useState} from 'react'
import type {Data} from '../../shared/client'
const labels = {met:'Đáp ứng',missing:'Chưa đáp ứng',unknown:'Chưa rõ',excluded:'Không xét'}
const kind = {required:'Bắt buộc', preferred:'Ưu tiên', excluded:'Loại trừ'}
const source = {work:'Công việc', education:'Học tập', project:'Dự án', self_report:'Tự khai'}
export function Comparison({result:r,names,job}:{result:Data['Analysis'],names:Map<string,string>,job:Data['JD']}){
  const [filter,setFilter]=useState('all')
  const shown=r.items.filter(i=>filter==='all'||i.status===filter)
  const exp = !job.min_experience_months ? 'Vị trí này không yêu cầu số tháng kinh nghiệm tối thiểu.'
    : r.experience_gap_months===null ? 'Cần xác nhận thời gian làm việc của ứng viên.'
    : r.experience_gap_months===0 ? 'Đủ số tháng kinh nghiệm yêu cầu.'
    : 'Còn thiếu '+r.experience_gap_months+' tháng so với yêu cầu '+job.min_experience_months+' tháng.'
  return <section>
    <div className="summary" aria-live="polite">
      <div><strong>{r.required_coverage_pct===null?'—':r.required_coverage_pct+'%'}</strong>
        <div>{r.required_total ? <b>{r.required_met}/{r.required_total} yêu cầu bắt buộc có bằng chứng</b> : <b>Không có yêu cầu bắt buộc</b>}
        <p>{exp}</p></div>
      </div>
      <div className="bar" aria-hidden>{r.items.filter(i=>i.kind==='required').map(i=>
        <span className={i.status} key={i.requirement_id}/>)}</div>
    </div>
    <div className="tools"><h2>Chi tiết đối chiếu <small>{shown.length}/{r.items.length}</small></h2>
      <select aria-label="Lọc trạng thái" value={filter} onChange={e=>setFilter(e.target.value)}>
        <option value="all">Tất cả trạng thái</option>
        {Object.entries(labels).map(([key,v])=><option key={key} value={key}>{v}</option>)}
      </select>
    </div>
    <table><thead><tr><th>Yêu cầu trong JD</th><th>Bằng chứng trong CV</th><th>Trạng thái</th></tr></thead>
      <tbody>{shown.map(i=><tr key={i.requirement_id}>
        <th scope="row"><span className="kind">{kind[i.kind]}</span>
          {i.any_of.map(k=>names.get(k)||k).join(' hoặc ')}<p>{i.quote}</p>
        </th>
        <td>{i.evidence.length?i.evidence.map(e=><div key={e.evidence_id}>
          <span className="kind">{source[e.source]} · {e.evidence_id}</span>{e.quote}</div>):i.reason}</td>
        <td><span className={'status '+i.status}>{labels[i.status]}</span>
          {i.evidence.length>0&&i.status==='unknown'&&<p>{i.reason}</p>}</td>
      </tr>)}</tbody>
    </table>
    {!shown.length && <p className="empty">Không có mục nào ở trạng thái này. <button onClick={()=>setFilter('all')}>Xem tất cả</button></p>}
    <footer>{r.cv_version_id} / {r.jd_version_id} · Từ điển {r.dictionary_version} · Quy tắc {r.rules_version}
      <details><summary>Xem dữ liệu JSON</summary><pre>{JSON.stringify(r,null,2)}</pre></details>
    </footer>
  </section>
}
