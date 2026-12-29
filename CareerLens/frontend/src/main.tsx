import {useEffect,useState} from 'react'
import {createRoot} from 'react-dom/client'
import {call, type Data} from './shared/client'
import {Profiles} from './features/cv/Profiles'
import {Jobs} from './features/jobs/Jobs'
import {Comparison} from './features/matching/Comparison'
import './style.css'

function App(){
  const [cvs,setCVs]=useState<Data['CV'][]>([])
  const [jobs,setJobs]=useState<Data['JD'][]>([])
  const [names,setNames]=useState(new Map<string,string>())
  const [cv,setCV]=useState(''), [jd,setJD]=useState('')
  const [busy,setBusy]=useState(true), [error,setError]=useState(false)
  const [result,setResult]=useState<Data['Analysis']|null>(null)

  async function run(c:string,j:string){
    setBusy(true); setResult(null); setError(false)
    try {setResult(await call<Data['Analysis']>('analyses',{cv_version_id:c,jd_version_id:j}))}
    catch{ setError(true) }
    finally{ setBusy(false) }
  }
  useEffect(()=>{
    Promise.all([call<Data['CV'][]>('cvs'),call<Data['JD'][]>('jobs'),call<Data['Dictionary']>('skills')])
      .then(([cs,js,dict])=>{
        setCVs(cs); setJobs(js); setNames(new Map(dict.skills.map(s=>[s.skill_id,s.name])))
        setCV(cs[0].cv_version_id);setJD(js[0].jd_version_id)
        return run(cs[0].cv_version_id,js[0].jd_version_id)
      }).catch(()=>{setError(true);setBusy(false)})
  },[])
  return <>
    <header><div><b><i aria-hidden/>CareerLens</b><span>Dữ liệu giả lập</span></div></header>
    <main>
      <h1 className="ts-title">Đối chiếu kỹ năng</h1>
      <p>Kiểm tra từng yêu cầu của vị trí tuyển dụng qua dẫn chứng trong hồ sơ.</p>
      <fieldset disabled={busy}>
        <Profiles rows={cvs} value={cv} onPick={v=>{setCV(v); setResult(null)}}/>
        <Jobs rows={jobs} value={jd} onPick={v=>{setJD(v); setResult(null)}}/>
        <button disabled={!cv||!jd} onClick={()=>run(cv,jd)}>{busy?'Đang xử lý…':'Đối chiếu →'}</button>
      </fieldset>
      {error && <p role="alert">Không tải được dữ liệu. Kiểm tra FastAPI rồi <a href="/">tải lại</a>.</p>}
      {result && <Comparison result={result} names={names} job={jobs.find(j=>j.jd_version_id===jd)!}/>}
      {!result&&!busy&&!error&&<p role="status">Bấm Đối chiếu để xem kết quả cho lựa chọn mới.</p>}
    </main>
  </>
}
createRoot(document.getElementById('root')!).render(<App/>)
